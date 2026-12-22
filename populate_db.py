import asyncio
from datetime import date

from sqlalchemy import delete, select

from database import AsyncSessionLocal, engine
from models import STANDAARDTEAMS, Inroostering, Team, Vrijwilliger


def nep(voornaam: str, achternaam: str, team: str, geboortedatum: date | None, ehbo: str) -> dict[str, object]:
    return {
        "naam": f"{voornaam} {achternaam}",
        "email": f"{voornaam.lower()}@voorbeeld.nl",
        "team": team,
        "geboortedatum": geboortedatum,
        "ehbo": ehbo,
    }


NEPDATA: list[dict[str, object]] = [
    nep("Sanne", "de Boer", "bar", date(2004, 11, 2), "ja"),
    nep("Milan", "Visser", "bar", date(2009, 6, 19), "nee"),
    nep("Fatima", "El Amrani", "kassa", date(2007, 3, 14), "nee"),
    nep("Joep", "Hendriks", "opbouw", None, "onbekend"),
    nep("Lotte", "Mulder", "informatie", date(1995, 8, 21), "ja"),
    nep("Daan", "Kuipers", "opbouw", date(2002, 5, 30), "nee"),
    nep("Noor", "Bakker", "bar", date(1998, 12, 9), "onbekend"),
    nep("Emre", "Yilmaz", "opbouw", date(1991, 2, 17), "nee"),
    nep("Tess", "Vermeer", "kassa", date(2010, 10, 5), "nee"),
    nep("Ruben", "Smit", "informatie", date(1985, 7, 11), "ja"),
    nep("Aisha", "Bouzid", "bar", date(2006, 1, 26), "nee"),
    nep("Willem", "Postma", "kassa", date(1963, 4, 8), "onbekend"),
    nep("Femke", "Dijkstra", "opbouw", date(2000, 9, 19), "nee"),
    nep("Jayden", "Pinas", "bar", date(2008, 8, 3), "nee"),
]

ROOSTER: dict[str, list[str]] = {
    "opbouw-donderdag": ["daan", "emre"],
    "opbouw-camping": ["milan"],
    "kassa-vrijdag": ["willem", "tess"],
    "ehbo-post-vrijdag": ["ruben"],
    "bar-vrijdagavond": ["noor"],
    "informatie-zaterdag": ["femke"],
    "kassa-zaterdag": ["fatima"],
    "ehbo-post-zaterdag": ["lotte"],
    "bar-zaterdagavond": ["aisha", "jayden"],
    "afbouw-zondag": ["daan", "emre"],
}


async def vul_database() -> None:
    async with AsyncSessionLocal() as db:
        # Vrijwilligers en teams die je zelf hebt toegevoegd, blijven staan.
        await db.execute(delete(Inroostering))
        await db.execute(
            delete(Vrijwilliger).where(Vrijwilliger.email.in_([gegevens["email"] for gegevens in NEPDATA]))
        )
        bestaande_teams = (await db.scalars(select(Team.naam))).all()
        db.add_all(Team(naam=naam) for naam in STANDAARDTEAMS if naam not in bestaande_teams)
        await db.flush()

        vrijwilligers = [Vrijwilliger(**gegevens) for gegevens in NEPDATA]
        db.add_all(vrijwilligers)
        await db.flush()
        id_van = {vrijwilliger.email.split("@")[0]: vrijwilliger.id for vrijwilliger in vrijwilligers}
        db.add_all(
            Inroostering(dienst_id=dienst_id, vrijwilliger_id=id_van[voornaam])
            for dienst_id, voornamen in ROOSTER.items()
            for voornaam in voornamen
        )
        await db.commit()
    await engine.dispose()
    print(f"De nepdata staat klaar: {len(NEPDATA)} vrijwilligers en een half gevuld rooster.")


if __name__ == "__main__":
    asyncio.run(vul_database())
