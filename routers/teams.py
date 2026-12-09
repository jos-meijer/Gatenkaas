from fastapi import APIRouter, HTTPException, status
from sqlalchemy import func, select, update

import models
from database import DbSession
from routers.fouten import veldfout
from schemas import TeamCreate, TeamResponse

router = APIRouter()


async def alle_teams(db: DbSession) -> list[models.Team]:
    result = await db.execute(select(models.Team).order_by(models.Team.id))
    return list(result.scalars().all())


async def team_met_naam(db: DbSession, naam: str) -> models.Team | None:
    result = await db.execute(select(models.Team).where(models.Team.naam == naam))
    return result.scalar_one_or_none()


async def team_of_404(db: DbSession, naam: str) -> models.Team:
    team = await team_met_naam(db, naam)
    if not team:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Team niet gevonden")
    return team


async def naam_is_vrij_of_409(db: DbSession, naam: str) -> None:
    if await team_met_naam(db, naam):
        raise veldfout(status.HTTP_409_CONFLICT, "naam", "Er is al een team met deze naam.")


@router.get("", response_model=list[TeamResponse])
async def teams_ophalen(db: DbSession):
    return await alle_teams(db)


@router.post("", response_model=TeamResponse, status_code=status.HTTP_201_CREATED)
async def team_toevoegen(team: TeamCreate, db: DbSession):
    await naam_is_vrij_of_409(db, team.naam)
    nieuw_team = models.Team(naam=team.naam)
    db.add(nieuw_team)
    await db.commit()
    await db.refresh(nieuw_team)
    return nieuw_team


@router.get("/{naam}", response_model=TeamResponse)
async def team_ophalen(naam: str, db: DbSession):
    return await team_of_404(db, naam)


@router.put("/{naam}", response_model=TeamResponse)
async def team_wijzigen(naam: str, wijziging: TeamCreate, db: DbSession):
    team = await team_of_404(db, naam)
    if wijziging.naam != team.naam:
        await naam_is_vrij_of_409(db, wijziging.naam)
        await db.execute(
            update(models.Vrijwilliger).where(models.Vrijwilliger.team == team.naam).values(team=wijziging.naam)
        )
        team.naam = wijziging.naam
        await db.commit()
        await db.refresh(team)
    return team


@router.delete("/{naam}", status_code=status.HTTP_204_NO_CONTENT)
async def team_verwijderen(naam: str, db: DbSession):
    team = await team_of_404(db, naam)
    aantal = await db.scalar(select(func.count()).where(models.Vrijwilliger.team == team.naam))
    if aantal:
        vrijwilligers = "vrijwilliger" if aantal == 1 else "vrijwilligers"
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Team {team.naam} heeft nog {aantal} {vrijwilligers}. Verplaats of verwijder die eerst.",
        )
    await db.delete(team)
    await db.commit()
