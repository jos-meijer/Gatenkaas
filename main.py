from contextlib import asynccontextmanager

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
from database import DbSession, engine
from regels.diensten import DIENSTEN
from regels.indeling import KAN_INGEDEELD_WORDEN, KAN_NIET, ONVOLDOENDE_INFORMATIE, REGELS, beoordeel, indeling, telling
from routers import diensten, teams, vrijwilligers
from routers.diensten import dienst_of_404
from routers.teams import alle_teams, team_of_404
from routers.vrijwilligers import alle_vrijwilligers, vrijwilliger_of_404
from schemas import nederlandse_foutmeldingen


@asynccontextmanager
async def lifespan(_app: FastAPI):
    yield
    await engine.dispose()


app = FastAPI(title="Crewplanner", lifespan=lifespan)

app.mount("/static", StaticFiles(directory="static"), name="static")

KLEUR = {
    KAN_INGEDEELD_WORDEN: "success",
    KAN_NIET: "danger",
    ONVOLDOENDE_INFORMATIE: "warning",
}
KORT = {
    KAN_INGEDEELD_WORDEN: ("kan", "kunnen"),
    ONVOLDOENDE_INFORMATIE: ("onvoldoende informatie", "onvoldoende informatie"),
    KAN_NIET: ("kan niet", "kunnen niet"),
}


def vaste_waarden(_request: Request) -> dict[str, object]:
    return {"KLEUR": KLEUR, "KORT": KORT, "REGELS": REGELS}


templates = Jinja2Templates(directory="templates", context_processors=[vaste_waarden])

app.include_router(vrijwilligers.router, prefix="/api/vrijwilligers", tags=["vrijwilligers"])
app.include_router(diensten.router, prefix="/api/diensten", tags=["diensten"])
app.include_router(teams.router, prefix="/api/teams", tags=["teams"])


@app.middleware("http")
async def beveiligingsheaders(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Frame-Options"] = "SAMEORIGIN"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


@app.get("/health")
async def health(db: DbSession):
    try:
        await db.execute(select(models.Team.id).limit(1))
        await db.execute(select(models.Vrijwilliger.id).limit(1))
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database niet bereikbaar of niet bijgewerkt",
        ) from exc
    return {"status": "ok"}


@app.get("/", include_in_schema=False, name="home")
async def home(request: Request, db: DbSession):
    vrijwilligers_lijst = await alle_vrijwilligers(db)
    per_dag = {}
    for dienst in DIENSTEN:
        per_dag.setdefault(dienst.dag, []).append({"dienst": dienst, "telling": telling(dienst, vrijwilligers_lijst)})
    for diensten_van_de_dag in per_dag.values():
        diensten_van_de_dag.sort(key=lambda regel: regel["dienst"].tijd)
    return templates.TemplateResponse(
        request, "home.html", {"title": "Diensten", "per_dag": per_dag, "totaal": len(vrijwilligers_lijst)}
    )


@app.get("/diensten/{dienst_id}", include_in_schema=False, name="dienst")
async def dienst_pagina(request: Request, dienst_id: str, db: DbSession):
    dienst = dienst_of_404(dienst_id)
    resultaten = indeling(dienst, await alle_vrijwilligers(db))
    groepen = {
        uitkomst: [resultaat for resultaat in resultaten if resultaat["uitkomst"] == uitkomst]
        for uitkomst in (KAN_INGEDEELD_WORDEN, ONVOLDOENDE_INFORMATIE, KAN_NIET)
    }
    return templates.TemplateResponse(
        request, "dienst.html", {"title": dienst.naam, "dienst": dienst, "groepen": groepen}
    )


@app.get("/vrijwilligers", include_in_schema=False, name="vrijwilligers")
async def vrijwilligers_pagina(request: Request, db: DbSession):
    return templates.TemplateResponse(
        request, "vrijwilligers.html", {"title": "Vrijwilligers", "vrijwilligers": await alle_vrijwilligers(db)}
    )


@app.get("/vrijwilligers/{vrijwilliger_id}", include_in_schema=False, name="vrijwilliger")
async def vrijwilliger_pagina(request: Request, vrijwilliger_id: int, db: DbSession):
    vrijwilliger = await vrijwilliger_of_404(db, vrijwilliger_id)
    beoordelingen = [(dienst, *beoordeel(vrijwilliger, dienst)) for dienst in DIENSTEN]
    return templates.TemplateResponse(
        request,
        "vrijwilliger.html",
        {"title": vrijwilliger.naam, "vrijwilliger": vrijwilliger, "beoordelingen": beoordelingen},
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
        },
    )


@app.exception_handler(StarletteHTTPException)
async def http_fout(request: Request, exception: StarletteHTTPException):
    if request.url.path.startswith("/api") or request.url.path == "/health":
        return await http_exception_handler(request, exception)
    melding = exception.detail or "Er ging iets mis. Controleer je verzoek en probeer het opnieuw."
    return templates.TemplateResponse(
        request,
        "error.html",
        {"title": exception.status_code, "status_code": exception.status_code, "melding": melding},
        status_code=exception.status_code,
    )


@app.exception_handler(RequestValidationError)
async def validatiefout(request: Request, exception: RequestValidationError):
    if request.url.path.startswith("/api"):
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content={"detail": jsonable_encoder(nederlandse_foutmeldingen(exception.errors()))},
        )
    return templates.TemplateResponse(
        request,
        "error.html",
        {
            "title": status.HTTP_422_UNPROCESSABLE_CONTENT,
            "status_code": status.HTTP_422_UNPROCESSABLE_CONTENT,
            "melding": "Dit verzoek is ongeldig. Controleer wat je hebt ingevuld.",
        },
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
    )
