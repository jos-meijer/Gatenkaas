from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING, TypedDict

from regels.diensten import Dienst

if TYPE_CHECKING:
    from models import Vrijwilliger

KAN_INGEDEELD_WORDEN = "Kan ingedeeld worden"
KAN_NIET = "Kan niet"
ONVOLDOENDE_INFORMATIE = "Onvoldoende informatie"

REGELS: list[str] = [
    "Een volle dienst kan niemand meer bij",
    "Voor een EHBO-dienst heb je een EHBO-diploma nodig",
    "Als de leeftijd onbekend is, is er onvoldoende informatie",
    "Elke dienst heeft een minimale leeftijd",
]


class IndelingRegel(TypedDict):
    vrijwilliger: Vrijwilliger
    uitkomst: str
    reden: str


def beoordeel(vrijwilliger: Vrijwilliger, dienst: Dienst) -> tuple[str, str]:
    if dienst.status == "vol":
        return KAN_NIET, "De dienst is al vol"
    if dienst.ehbo_nodig and not vrijwilliger.heeft_ehbo:
        return KAN_NIET, "Voor deze dienst heb je een EHBO-diploma nodig"
    if vrijwilliger.leeftijd is None:
        return ONVOLDOENDE_INFORMATIE, "De leeftijd ontbreekt"
    if vrijwilliger.leeftijd < dienst.minimale_leeftijd:
        return KAN_NIET, f"Voor deze dienst moet je minstens {dienst.minimale_leeftijd} zijn"
    return KAN_INGEDEELD_WORDEN, "De vrijwilliger voldoet aan alle voorwaarden"


def indeling(dienst: Dienst, vrijwilligers: Sequence[Vrijwilliger]) -> list[IndelingRegel]:
    resultaten: list[IndelingRegel] = []
    for vrijwilliger in vrijwilligers:
        uitkomst, reden = beoordeel(vrijwilliger, dienst)
        resultaten.append({"vrijwilliger": vrijwilliger, "uitkomst": uitkomst, "reden": reden})
    return resultaten


def telling(dienst: Dienst, vrijwilligers: Sequence[Vrijwilliger]) -> dict[str, int]:
    aantallen = {KAN_INGEDEELD_WORDEN: 0, ONVOLDOENDE_INFORMATIE: 0, KAN_NIET: 0}
    for resultaat in indeling(dienst, vrijwilligers):
        aantallen[resultaat["uitkomst"]] += 1
    return aantallen


def aantal_dat_kan(dienst: Dienst, vrijwilligers: Sequence[Vrijwilliger]) -> int:
    return telling(dienst, vrijwilligers)[KAN_INGEDEELD_WORDEN]
