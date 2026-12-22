from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import date
from typing import TYPE_CHECKING, TypedDict

from regels.diensten import DIENSTEN, Dienst, overlapt

if TYPE_CHECKING:
    from models import Vrijwilliger

INGEROOSTERD = "Ingeroosterd"
KAN_INGEDEELD_WORDEN = "Kan ingedeeld worden"
KAN_NIET = "Kan niet"
ONVOLDOENDE_INFORMATIE = "Onvoldoende informatie"

REGELS: list[str] = [
    "Een volle dienst kan niemand meer bij",
    "Niemand staat op twee diensten die overlappen",
    "Voor een EHBO-dienst heb je een EHBO-diploma nodig, en onbekend telt als nee",
    "Als de geboortedatum ontbreekt, is er onvoldoende informatie",
    "Elke dienst heeft een minimale leeftijd, en de leeftijd op de dag van de dienst telt",
]


class IndelingRegel(TypedDict):
    vrijwilliger: Vrijwilliger
    uitkomst: str
    reden: str


def leeftijd_op(geboortedatum: date, datum: date) -> int:
    nog_niet_jarig = (datum.month, datum.day) < (geboortedatum.month, geboortedatum.day)
    return datum.year - geboortedatum.year - nog_niet_jarig


def beoordeel_voorwaarden(vrijwilliger: Vrijwilliger, dienst: Dienst) -> tuple[str, str]:
    if dienst.ehbo_nodig and vrijwilliger.ehbo == "onbekend":
        return KAN_NIET, "Onbekend of er een EHBO-diploma is, en dat telt als nee"
    if dienst.ehbo_nodig and vrijwilliger.ehbo != "ja":
        return KAN_NIET, "Voor deze dienst heb je een EHBO-diploma nodig"
    if vrijwilliger.geboortedatum is None:
        return ONVOLDOENDE_INFORMATIE, "De geboortedatum ontbreekt"
    leeftijd = leeftijd_op(vrijwilliger.geboortedatum, dienst.datum)
    if leeftijd < dienst.minimale_leeftijd:
        return KAN_NIET, f"Is dan {leeftijd}. Voor deze dienst moet je minstens {dienst.minimale_leeftijd} zijn"
    return KAN_INGEDEELD_WORDEN, "De vrijwilliger voldoet aan alle voorwaarden"


def beoordeel(
    vrijwilliger: Vrijwilliger, dienst: Dienst, bezet: int = 0, eigen_diensten: Sequence[Dienst] = ()
) -> tuple[str, str]:
    if bezet >= dienst.aantal_nodig:
        return KAN_NIET, "De dienst is al vol"
    for eigen_dienst in eigen_diensten:
        if overlapt(eigen_dienst, dienst):
            return KAN_NIET, f"Staat dan al op {eigen_dienst.naam}, {eigen_dienst.tijd}"
    return beoordeel_voorwaarden(vrijwilliger, dienst)


@dataclass
class Rooster:
    """Wie er op welke dienst staat: per dienst-id de id's van de vrijwilligers."""

    plekken: dict[str, list[int]] = field(default_factory=dict)

    def ingeroosterd(self, dienst: Dienst) -> list[int]:
        return self.plekken.get(dienst.id, [])

    def vrij(self, dienst: Dienst) -> int:
        return dienst.aantal_nodig - len(self.ingeroosterd(dienst))

    def diensten_van(self, vrijwilliger: Vrijwilliger) -> list[Dienst]:
        return [dienst for dienst in DIENSTEN if vrijwilliger.id in self.ingeroosterd(dienst)]

    def uren_van(self, vrijwilliger: Vrijwilliger) -> int:
        return sum(dienst.uren for dienst in self.diensten_van(vrijwilliger))

    def beoordeel(self, vrijwilliger: Vrijwilliger, dienst: Dienst) -> tuple[str, str]:
        ingeroosterd = self.ingeroosterd(dienst)
        if vrijwilliger.id in ingeroosterd:
            return INGEROOSTERD, "Staat op deze dienst"
        return beoordeel(vrijwilliger, dienst, len(ingeroosterd), self.diensten_van(vrijwilliger))


def indeling(dienst: Dienst, vrijwilligers: Sequence[Vrijwilliger], rooster: Rooster) -> list[IndelingRegel]:
    resultaten: list[IndelingRegel] = []
    for vrijwilliger in vrijwilligers:
        uitkomst, reden = rooster.beoordeel(vrijwilliger, dienst)
        resultaten.append({"vrijwilliger": vrijwilliger, "uitkomst": uitkomst, "reden": reden})
    return resultaten


def telling(dienst: Dienst, vrijwilligers: Sequence[Vrijwilliger], rooster: Rooster) -> dict[str, int]:
    aantallen = {INGEROOSTERD: 0, KAN_INGEDEELD_WORDEN: 0, ONVOLDOENDE_INFORMATIE: 0, KAN_NIET: 0}
    for resultaat in indeling(dienst, vrijwilligers, rooster):
        aantallen[resultaat["uitkomst"]] += 1
    return aantallen


def aantal_dat_kan(dienst: Dienst, vrijwilligers: Sequence[Vrijwilliger], rooster: Rooster) -> int:
    return telling(dienst, vrijwilligers, rooster)[KAN_INGEDEELD_WORDEN]


def voorstel(vrijwilligers: Sequence[Vrijwilliger], rooster: Rooster) -> list[tuple[Dienst, Vrijwilliger]]:
    """Vult de lastigste dienst eerst, telkens met wie de minste uren heeft. Het rooster zelf verandert niet."""
    concept = Rooster({dienst_id: list(plekken) for dienst_id, plekken in rooster.plekken.items()})
    paren: list[tuple[Dienst, Vrijwilliger]] = []
    while True:
        opties: list[tuple[int, Dienst, list[Vrijwilliger]]] = []
        for dienst in DIENSTEN:
            kandidaten = [
                vrijwilliger
                for vrijwilliger in vrijwilligers
                if concept.beoordeel(vrijwilliger, dienst)[0] == KAN_INGEDEELD_WORDEN
            ]
            if kandidaten:
                opties.append((len(kandidaten) - concept.vrij(dienst), dienst, kandidaten))
        if not opties:
            return paren
        _, dienst, kandidaten = min(opties, key=lambda optie: optie[0])
        gekozen = min(kandidaten, key=lambda vrijwilliger: (concept.uren_van(vrijwilliger), vrijwilliger.naam))
        concept.plekken.setdefault(dienst.id, []).append(gekozen.id)
        paren.append((dienst, gekozen))
