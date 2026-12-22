"""Alleen dit bestand verandert wie er op een dienst staat."""

import asyncio

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from models import Inroostering, Vrijwilliger
from regels.diensten import Dienst
from regels.indeling import KAN_INGEDEELD_WORDEN, beoordeel_voorwaarden
from routers.rooster import huidig_rooster

# Wijzigingen gaan één voor één. Anders zien twee verzoeken dezelfde vrije plek, en raakt een dienst te vol.
# Dit werkt zolang de app als één proces draait.
slot = asyncio.Lock()


class InroosterFout(Exception):
    """De wijziging gaat niet door. De tekst zegt waarom, in gewone taal."""


class NietGevonden(InroosterFout):
    pass


class KanNiet(InroosterFout):
    pass


class BevestigingNodig(InroosterFout):
    pass


async def vrijwilliger_met_id(db: AsyncSession, vrijwilliger_id: int) -> Vrijwilliger:
    vrijwilliger = await db.get(Vrijwilliger, vrijwilliger_id)
    if not vrijwilliger:
        raise NietGevonden("Vrijwilliger niet gevonden")
    return vrijwilliger


async def zet_op_dienst(db: AsyncSession, dienst: Dienst, vrijwilliger_id: int) -> Vrijwilliger:
    async with slot:
        vrijwilliger = await vrijwilliger_met_id(db, vrijwilliger_id)
        uitkomst, reden = (await huidig_rooster(db)).beoordeel(vrijwilliger, dienst)
        if uitkomst != KAN_INGEDEELD_WORDEN:
            raise KanNiet(f"{vrijwilliger.naam} kan niet op {dienst.naam}. {reden}.")
        db.add(Inroostering(dienst_id=dienst.id, vrijwilliger_id=vrijwilliger.id))
        await db.commit()
        return vrijwilliger


async def haal_van_dienst(db: AsyncSession, dienst: Dienst, vrijwilliger_id: int) -> None:
    async with slot:
        inroostering = await db.scalar(
            select(Inroostering).where(
                Inroostering.dienst_id == dienst.id, Inroostering.vrijwilliger_id == vrijwilliger_id
            )
        )
        if not inroostering:
            raise NietGevonden("Deze vrijwilliger staat niet op de dienst")
        await db.delete(inroostering)
        await db.commit()


async def wijzig_vrijwilliger(
    db: AsyncSession, vrijwilliger_id: int, gegevens: dict[str, object], bevestigd: bool
) -> Vrijwilliger:
    """Wie door de wijziging niet meer voldoet, gaat van de dienst af. Dat moet eerst bevestigd zijn."""
    async with slot:
        vrijwilliger = await vrijwilliger_met_id(db, vrijwilliger_id)
        gewijzigd = Vrijwilliger(**gegevens)
        vervalt: dict[Dienst, str] = {}
        for dienst in (await huidig_rooster(db)).diensten_van(vrijwilliger):
            uitkomst, reden = beoordeel_voorwaarden(gewijzigd, dienst)
            if uitkomst != KAN_INGEDEELD_WORDEN:
                vervalt[dienst] = reden
        if vervalt and not bevestigd:
            diensten = " ".join(f"{dienst.naam}: {reden}." for dienst, reden in vervalt.items())
            raise BevestigingNodig(
                f"{gewijzigd.naam} gaat van de dienst af. {diensten} Klik op Toch opslaan als dat klopt."
            )
        for veld, waarde in gegevens.items():
            setattr(vrijwilliger, veld, waarde)
        await db.execute(
            delete(Inroostering).where(
                Inroostering.vrijwilliger_id == vrijwilliger_id,
                Inroostering.dienst_id.in_([dienst.id for dienst in vervalt]),
            )
        )
        await db.commit()
        return vrijwilliger


async def verwijder_vrijwilliger(db: AsyncSession, vrijwilliger_id: int) -> None:
    async with slot:
        vrijwilliger = await vrijwilliger_met_id(db, vrijwilliger_id)
        await db.execute(delete(Inroostering).where(Inroostering.vrijwilliger_id == vrijwilliger_id))
        await db.delete(vrijwilliger)
        await db.commit()
