from sqlalchemy import select

import models
from database import DbSession
from regels.indeling import Rooster


async def alle_vrijwilligers(db: DbSession, team: str | None = None) -> list[models.Vrijwilliger]:
    query = select(models.Vrijwilliger).order_by(models.Vrijwilliger.naam)
    if team:
        query = query.where(models.Vrijwilliger.team == team)
    result = await db.execute(query)
    return list(result.scalars().all())


async def huidig_rooster(db: DbSession) -> Rooster:
    result = await db.execute(select(models.Inroostering).order_by(models.Inroostering.id))
    inroosteringen = result.scalars().all()
    vrijwilligers = await alle_vrijwilligers(db)
    bekend = {vrijwilliger.id for vrijwilliger in vrijwilligers}
    plekken: dict[str, list[int]] = {}
    for inroostering in inroosteringen:
        # Tussen de twee vragen aan de database kan iemand net verwijderd zijn.
        if inroostering.vrijwilliger_id in bekend:
            plekken.setdefault(inroostering.dienst_id, []).append(inroostering.vrijwilliger_id)
    return Rooster(plekken, vrijwilligers)
