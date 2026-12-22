from sqlalchemy import select

import models
from database import DbSession
from regels.indeling import Rooster


async def huidig_rooster(db: DbSession) -> Rooster:
    result = await db.execute(select(models.Inroostering).order_by(models.Inroostering.id))
    plekken: dict[str, list[int]] = {}
    for inroostering in result.scalars():
        plekken.setdefault(inroostering.dienst_id, []).append(inroostering.vrijwilliger_id)
    return Rooster(plekken)
