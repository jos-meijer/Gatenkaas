from fastapi import APIRouter, HTTPException, UploadFile, status
from pydantic import ValidationError
from sqlalchemy import delete, select

import models
from database import DbSession
from regels.diensten import DIENSTEN
from regels.indeling import KAN_INGEDEELD_WORDEN, beoordeel_voorwaarden
from regels.uploaden import lees_bestand
from routers.fouten import veldfout
from routers.rooster import huidig_rooster
from routers.teams import alle_teams, team_met_naam
from schemas import (
    DienstBeoordeling,
    UploadControle,
    UploadRij,
    VrijwilligerCreate,
    VrijwilligerResponse,
    VrijwilligerUpdate,
    nederlandse_foutregels,
)

router = APIRouter()

MAX_BESTANDSGROOTTE = 2_000_000


async def vrijwilliger_of_404(db: DbSession, vrijwilliger_id: int) -> models.Vrijwilliger:
    vrijwilliger = await db.get(models.Vrijwilliger, vrijwilliger_id)
    if not vrijwilliger:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vrijwilliger niet gevonden")
    return vrijwilliger


async def alle_vrijwilligers(db: DbSession, team: str | None = None) -> list[models.Vrijwilliger]:
    query = select(models.Vrijwilliger).order_by(models.Vrijwilliger.naam)
    if team:
        query = query.where(models.Vrijwilliger.team == team)
    result = await db.execute(query)
    return list(result.scalars().all())


async def team_bestaat_of_422(db: DbSession, team: str) -> None:
    if not await team_met_naam(db, team):
        raise veldfout(status.HTTP_422_UNPROCESSABLE_CONTENT, "team", "Kies een van de mogelijkheden.")


@router.get("", response_model=list[VrijwilligerResponse])
async def vrijwilligers_ophalen(db: DbSession, team: str | None = None):
    return await alle_vrijwilligers(db, team)


@router.post("", response_model=VrijwilligerResponse, status_code=status.HTTP_201_CREATED)
async def vrijwilliger_toevoegen(vrijwilliger: VrijwilligerCreate, db: DbSession):
    await team_bestaat_of_422(db, vrijwilliger.team)
    nieuwe_vrijwilliger = models.Vrijwilliger(**vrijwilliger.model_dump())
    db.add(nieuwe_vrijwilliger)
    await db.commit()
    await db.refresh(nieuwe_vrijwilliger)
    return nieuwe_vrijwilliger


async def controleer_bestand(db: DbSession, bestand: UploadFile) -> tuple[list[UploadRij], list[VrijwilligerCreate]]:
    try:
        if (bestand.size or 0) > MAX_BESTANDSGROOTTE:
            raise ValueError("Dit bestand is te groot. Het mag hooguit 2 MB zijn.")
        gegevens_per_rij = lees_bestand(bestand.filename or "", await bestand.read())
    except ValueError as fout:
        raise veldfout(status.HTTP_422_UNPROCESSABLE_CONTENT, "bestand", str(fout)) from fout
    teams = {team.naam for team in await alle_teams(db)}
    bekend = {(vrijwilliger.naam, vrijwilliger.email) for vrijwilliger in await alle_vrijwilligers(db)}
    rijen: list[UploadRij] = []
    goed: list[VrijwilligerCreate] = []
    for gegevens in gegevens_per_rij:
        fouten: list[str] = []
        try:
            vrijwilliger = VrijwilligerCreate.model_validate(gegevens)
        except ValidationError as fout:
            fouten = nederlandse_foutregels(fout.errors())
        else:
            if vrijwilliger.team not in teams:
                fouten = [f"Team: {vrijwilliger.team} bestaat niet."]
            elif (vrijwilliger.naam, vrijwilliger.email) in bekend:
                fouten = ["Staat er al in."]
            else:
                bekend.add((vrijwilliger.naam, vrijwilliger.email))
                goed.append(vrijwilliger)
        rijen.append(UploadRij(naam=gegevens["naam"] or "", email=gegevens["email"] or "", fouten=fouten))
    return rijen, goed


@router.post("/uploaden/controle", response_model=UploadControle)
async def bestand_controleren(bestand: UploadFile, db: DbSession):
    rijen, goed = await controleer_bestand(db, bestand)
    return UploadControle(rijen=rijen, aantal_goed=len(goed))


@router.post("/uploaden", response_model=list[VrijwilligerResponse], status_code=status.HTTP_201_CREATED)
async def vrijwilligers_uploaden(bestand: UploadFile, db: DbSession):
    _, goed = await controleer_bestand(db, bestand)
    nieuw = [models.Vrijwilliger(**vrijwilliger.model_dump()) for vrijwilliger in goed]
    db.add_all(nieuw)
    await db.commit()
    for vrijwilliger in nieuw:
        await db.refresh(vrijwilliger)
    return nieuw


@router.get("/{vrijwilliger_id}", response_model=VrijwilligerResponse)
async def vrijwilliger_ophalen(vrijwilliger_id: int, db: DbSession):
    return await vrijwilliger_of_404(db, vrijwilliger_id)


@router.put("/{vrijwilliger_id}", response_model=VrijwilligerResponse)
async def vrijwilliger_wijzigen(
    vrijwilliger_id: int, wijziging: VrijwilligerUpdate, db: DbSession, bevestigd: bool = False
):
    vrijwilliger = await vrijwilliger_of_404(db, vrijwilliger_id)
    await team_bestaat_of_422(db, wijziging.team)
    eigen_diensten = (await huidig_rooster(db)).diensten_van(vrijwilliger)
    for veld, waarde in wijziging.model_dump().items():
        setattr(vrijwilliger, veld, waarde)

    vervalt = {}
    for dienst in eigen_diensten:
        uitkomst, reden = beoordeel_voorwaarden(vrijwilliger, dienst)
        if uitkomst != KAN_INGEDEELD_WORDEN:
            vervalt[dienst] = reden
    if vervalt and not bevestigd:
        diensten = " ".join(f"{dienst.naam}: {reden}." for dienst, reden in vervalt.items())
        melding = f"{vrijwilliger.naam} gaat van de dienst af. {diensten} Klik op Toch opslaan als dat klopt."
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={
                "bevestigen": True,
                "melding": melding,
            },
        )
    await db.execute(
        delete(models.Inroostering).where(
            models.Inroostering.vrijwilliger_id == vrijwilliger_id,
            models.Inroostering.dienst_id.in_([dienst.id for dienst in vervalt]),
        )
    )
    await db.commit()
    await db.refresh(vrijwilliger)
    return vrijwilliger


@router.delete("/{vrijwilliger_id}", status_code=status.HTTP_204_NO_CONTENT)
async def vrijwilliger_verwijderen(vrijwilliger_id: int, db: DbSession):
    vrijwilliger = await vrijwilliger_of_404(db, vrijwilliger_id)
    await db.execute(delete(models.Inroostering).where(models.Inroostering.vrijwilliger_id == vrijwilliger_id))
    await db.delete(vrijwilliger)
    await db.commit()


@router.get("/{vrijwilliger_id}/diensten", response_model=list[DienstBeoordeling])
async def diensten_beoordelen(vrijwilliger_id: int, db: DbSession):
    vrijwilliger = await vrijwilliger_of_404(db, vrijwilliger_id)
    rooster = await huidig_rooster(db)
    beoordelingen = []
    for dienst in DIENSTEN:
        uitkomst, reden = rooster.beoordeel(vrijwilliger, dienst)
        beoordelingen.append(DienstBeoordeling(dienst_id=dienst.id, dienst=dienst.naam, uitkomst=uitkomst, reden=reden))
    return beoordelingen
