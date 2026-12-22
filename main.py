from contextlib import asynccontextmanager
from datetime import date
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exception_handlers import http_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from starlette.exceptions import HTTPException as StarletteHTTPException

import models
from config import settings
from database import DbSession, engine
from inroosteren import BevestigingNodig, InroosterFout, NietGevonden
from regels.bericht import bericht_voor, link_voor
from regels.diensten import DIENSTEN
from regels.indeling import (
    INGEROOSTERD,
    KAN_INGEDEELD_WORDEN,
    KAN_NIET,
    ONVOLDOENDE_INFORMATIE,
    REGELS,
    aantal_dat_kan,
    indeling,
)
from routers import diensten, teams, vrijwilligers
from routers.diensten import dienst_of_404
from routers.rooster import huidig_rooster
from routers.teams import alle_teams, team_of_404
from routers.vrijwilligers import alle_vrijwilligers, vrijwilliger_of_404
from schemas import nederlandse_foutmeldingen


@asynccontextmanager
async def lifespan(_app: FastAPI):
    yield
    await engine.dispose()


app = FastAPI(title="Gatenkaas", lifespan=lifespan)

app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/mijn-diensten", StaticFiles(directory="docs/mijn-diensten", html=True), name="mijn_diensten")


def statisch(pad: str) -> str:
    # Het tijdstip van de laatste wijziging in de URL dwingt de browser om een gewijzigd bestand opnieuw op te halen.
    return f"/static/{pad}?v={Path('static', pad).stat().st_mtime_ns}"


def modules() -> dict[str, str]:
    # Een import zoals "./utils.js" krijgt zo ook het tijdstip mee. Anders kan de browser oude en nieuwe bestanden
    # mengen, en dan werkt geen enkele knop meer.
    return {f"/static/js/{bestand.name}": statisch(f"js/{bestand.name}") for bestand in Path("static/js").glob("*.js")}


def vaste_waarden(_request: Request) -> dict[str, object]:
    return {
        "INGEROOSTERD": INGEROOSTERD,
        "KAN_INGEDEELD_WORDEN": KAN_INGEDEELD_WORDEN,
        "ONVOLDOENDE_INFORMATIE": ONVOLDOENDE_INFORMATIE,
        "REGELS": REGELS,
        "modules": modules,
        "statisch": statisch,
    }


templates = Jinja2Templates(directory="templates", context_processors=[vaste_waarden])

app.include_router(vrijwilligers.router, prefix="/api/vrijwilligers", tags=["vrijwilligers"])
app.include_router(diensten.router, prefix="/api/diensten", tags=["diensten"])
app.include_router(teams.router, prefix="/api/teams", tags=["teams"])


BEVEILIGINGSHEADERS = {
    "Content-Security-Policy": "frame-ancestors 'self'",
    "X-Content-Type-Options": "nosniff",
}


@app.middleware("http")
async def vaste_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers.update(BEVEILIGINGSHEADERS)
    response.headers["Cache-Control"] = "no-cache"
    return response


@app.get("/health")
async def health(db: DbSession):
    try:
        await db.execute(select(models.Team.id).limit(1))
        await db.execute(select(models.Vrijwilliger.id).limit(1))
        await db.execute(select(models.Inroostering.id).limit(1))
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database niet bereikbaar of niet bijgewerkt",
        ) from exc
    return {"status": "ok"}


async def rooster_gegevens(db: DbSession) -> dict[str, object]:
    vrijwilligers_lijst = await alle_vrijwilligers(db)
    rooster = await huidig_rooster(db)
    met_id = {vrijwilliger.id: vrijwilliger for vrijwilliger in vrijwilligers_lijst}
    per_dag = {}
    for dienst in sorted(DIENSTEN, key=lambda dienst: dienst.begin):
        regel = {
            "dienst": dienst,
            "ingeroosterd": [met_id[vrijwilliger_id] for vrijwilliger_id in rooster.ingeroosterd(dienst)],
            "vrij": rooster.vrij(dienst),
            "kunnen": aantal_dat_kan(dienst, vrijwilligers_lijst, rooster),
        }
        per_dag.setdefault(dienst.dag_en_datum, []).append(regel)
    return {
        "per_dag": per_dag,
        "vrijwilligers": vrijwilligers_lijst,
        "onvolledig": [vrijwilliger for vrijwilliger in vrijwilligers_lijst if vrijwilliger.geboortedatum is None],
        "rooster": rooster,
        "nodig": sum(dienst.aantal_nodig for dienst in DIENSTEN),
        "vrij": sum(rooster.vrij(dienst) for dienst in DIENSTEN),
    }


@app.get("/", include_in_schema=False, name="overzicht")
async def overzicht_pagina(request: Request, db: DbSession):
    gegevens = await rooster_gegevens(db)
    return templates.TemplateResponse(request, "overzicht.html", {"title": "Overzicht", **gegevens})


@app.get("/rooster", include_in_schema=False, name="rooster")
async def rooster_pagina(request: Request, db: DbSession):
    gegevens = await rooster_gegevens(db)
    return templates.TemplateResponse(request, "rooster.html", {"title": "Rooster", **gegevens})


@app.get("/diensten/{dienst_id}", include_in_schema=False, name="dienst")
async def dienst_pagina(request: Request, dienst_id: str, db: DbSession):
    dienst = dienst_of_404(dienst_id)
    rooster = await huidig_rooster(db)
    resultaten = indeling(dienst, await alle_vrijwilligers(db), rooster)
    groepen = {
        uitkomst: [resultaat for resultaat in resultaten if resultaat["uitkomst"] == uitkomst]
        for uitkomst in (INGEROOSTERD, KAN_INGEDEELD_WORDEN, ONVOLDOENDE_INFORMATIE, KAN_NIET)
    }
    return templates.TemplateResponse(
        request, "dienst.html", {"title": dienst.naam, "dienst": dienst, "groepen": groepen, "rooster": rooster}
    )


@app.get("/vrijwilligers", include_in_schema=False, name="vrijwilligers")
async def vrijwilligers_pagina(request: Request, db: DbSession):
    return templates.TemplateResponse(
        request,
        "vrijwilligers.html",
        {
            "title": "Vrijwilligers",
            "vrijwilligers": await alle_vrijwilligers(db),
            "rooster": await huidig_rooster(db),
            "teams": await alle_teams(db),
        },
    )


@app.get("/vrijwilligers/{vrijwilliger_id}", include_in_schema=False, name="vrijwilliger")
async def vrijwilliger_pagina(request: Request, vrijwilliger_id: int, db: DbSession):
    vrijwilliger = await vrijwilliger_of_404(db, vrijwilliger_id)
    rooster = await huidig_rooster(db)
    eigen_diensten = rooster.diensten_van(vrijwilliger)
    beoordelingen = [(dienst, *rooster.beoordeel(vrijwilliger, dienst)) for dienst in DIENSTEN]
    return templates.TemplateResponse(
        request,
        "vrijwilliger.html",
        {
            "title": vrijwilliger.naam,
            "vrijwilliger": vrijwilliger,
            "beoordelingen": beoordelingen,
            "bericht": bericht_voor(vrijwilliger.naam, eigen_diensten),
            "link": link_voor(vrijwilliger.naam, eigen_diensten, settings.link_adres, date.today()),
            "link_werkt_overal": "127.0.0.1" not in settings.link_adres,
            "rooster": rooster,
            "teams": await alle_teams(db),
        },
    )


@app.get("/teams", include_in_schema=False, name="teams")
async def teams(request: Request, db: DbSession):
    alle = await alle_teams(db)
    if alle:
        return RedirectResponse(url=f"/teams/{alle[0].naam}")
    return templates.TemplateResponse(
        request, "team.html", {"title": "Teams", "teams": alle, "team": None, "leden": []}
    )


@app.get("/teams/{naam}", include_in_schema=False, name="team")
async def team_pagina(request: Request, naam: str, db: DbSession):
    team = await team_of_404(db, naam)
    return templates.TemplateResponse(
        request,
        "team.html",
        {
            "title": f"Team {team.naam.capitalize()}",
            "teams": await alle_teams(db),
            "team": team,
            "leden": await alle_vrijwilligers(db, team.naam),
            "rooster": await huidig_rooster(db),
        },
    )


def is_api(request: Request) -> bool:
    return request.url.path.startswith("/api") or request.url.path == "/health"


def foutpagina(request: Request, status_code: int, melding: str):
    gegevens = {"title": f"Fout {status_code}", "status_code": status_code, "melding": melding}
    return templates.TemplateResponse(request, "error.html", gegevens, status_code=status_code)


@app.exception_handler(StarletteHTTPException)
async def http_fout(request: Request, fout: StarletteHTTPException):
    if is_api(request):
        return await http_exception_handler(request, fout)
    melding = "Deze pagina bestaat niet." if fout.detail == "Not Found" else fout.detail
    return foutpagina(request, fout.status_code, melding)


@app.exception_handler(InroosterFout)
async def inroosterfout(_request: Request, fout: InroosterFout):
    code = status.HTTP_404_NOT_FOUND if isinstance(fout, NietGevonden) else status.HTTP_409_CONFLICT
    detail = {"bevestigen": True, "melding": str(fout)} if isinstance(fout, BevestigingNodig) else str(fout)
    return JSONResponse(status_code=code, content={"detail": detail})


@app.exception_handler(RequestValidationError)
async def validatiefout(request: Request, fout: RequestValidationError):
    code = status.HTTP_422_UNPROCESSABLE_CONTENT
    if is_api(request):
        meldingen = nederlandse_foutmeldingen(fout.errors())
        return JSONResponse(status_code=code, content={"detail": jsonable_encoder(meldingen)})
    return foutpagina(request, code, "Dit adres klopt niet. Ga terug en probeer het opnieuw.")
