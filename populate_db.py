import asyncio

from sqlalchemy import delete

from database import AsyncSessionLocal, engine
from models import STANDAARDTEAMS, Team, Vrijwilliger

NEPDATA: list[dict[str, object]] = [
    {"naam": "Sanne de Boer", "email": "sanne@voorbeeld.nl", "team": "bar", "leeftijd": 22, "heeft_ehbo": True},
    {"naam": "Milan Visser", "email": "milan@voorbeeld.nl", "team": "bar", "leeftijd": 17},
    {"naam": "Fatima El Amrani", "email": "fatima@voorbeeld.nl", "team": "kassa", "leeftijd": 19},
    {"naam": "Joep Hendriks", "email": "joep@voorbeeld.nl", "team": "opbouw", "leeftijd": None},
    {"naam": "Lotte Mulder", "email": "lotte@voorbeeld.nl", "team": "informatie", "leeftijd": 31, "heeft_ehbo": True},
]


async def vul_database() -> None:
    async with AsyncSessionLocal() as db:
        await db.execute(delete(Vrijwilliger))
        await db.execute(delete(Team))
        db.add_all(Team(naam=naam) for naam in STANDAARDTEAMS)
        await db.flush()
        db.add_all(Vrijwilliger(**gegevens) for gegevens in NEPDATA)
        await db.commit()
    await engine.dispose()
    print(f"De database is gevuld met {len(STANDAARDTEAMS)} teams en {len(NEPDATA)} vrijwilligers (nepdata).")


if __name__ == "__main__":
    asyncio.run(vul_database())
