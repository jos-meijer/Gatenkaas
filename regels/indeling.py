from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import date
from typing import TYPE_CHECKING, NamedTuple, TypedDict

from regels.diensten import DIENSTEN, Dienst, op_volgorde, overlapt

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


class Beoordeling(NamedTuple):
    """Of iemand op een dienst kan. De uitkomst en de reden zijn teksten voor op het scherm."""

    uitkomst: str
    reden: str

    @property
    def kan(self) -> bool:
        return self.uitkomst == KAN_INGEDEELD_WORDEN


class IndelingRegel(TypedDict):
    vrijwilliger: Vrijwilliger
    uitkomst: str
    reden: str
    aan_te_vullen: bool


class DienstStand(TypedDict):
    dienst: Dienst
    ingeroosterd: list[Vrijwilliger]
    vrij: int
    kunnen: int


def leeftijd_op(geboortedatum: date, datum: date) -> int:
    nog_niet_jarig = (datum.month, datum.day) < (geboortedatum.month, geboortedatum.day)
    return datum.year - geboortedatum.year - nog_niet_jarig


def ehbo_ontbreekt(vrijwilliger: Vrijwilliger, dienst: Dienst) -> bool:
    return dienst.ehbo_nodig and vrijwilliger.ehbo == "onbekend"


def beoordeel_voorwaarden(vrijwilliger: Vrijwilliger, dienst: Dienst) -> Beoordeling:
    if ehbo_ontbreekt(vrijwilliger, dienst):
        return Beoordeling(KAN_NIET, "Onbekend of er een EHBO-diploma is, en dat telt als nee")
    if dienst.ehbo_nodig and vrijwilliger.ehbo != "ja":
        return Beoordeling(KAN_NIET, "Voor deze dienst heb je een EHBO-diploma nodig")
    if vrijwilliger.geboortedatum is None:
        return Beoordeling(ONVOLDOENDE_INFORMATIE, "De geboortedatum ontbreekt")
    leeftijd = leeftijd_op(vrijwilliger.geboortedatum, dienst.datum)
    if leeftijd < dienst.minimale_leeftijd:
        return Beoordeling(
            KAN_NIET, f"Is dan {leeftijd}. Voor deze dienst moet je minstens {dienst.minimale_leeftijd} zijn"
        )
    return Beoordeling(KAN_INGEDEELD_WORDEN, "De vrijwilliger voldoet aan alle voorwaarden")


def beoordeel(
    vrijwilliger: Vrijwilliger, dienst: Dienst, bezet: int = 0, eigen_diensten: Sequence[Dienst] = ()
) -> Beoordeling:
    if bezet >= dienst.aantal_nodig:
        return Beoordeling(KAN_NIET, "De dienst is al vol")
    for eigen_dienst in eigen_diensten:
        if overlapt(eigen_dienst, dienst):
            return Beoordeling(KAN_NIET, f"Staat dan al op {eigen_dienst.naam}, {eigen_dienst.tijd}")
    return beoordeel_voorwaarden(vrijwilliger, dienst)


@dataclass
class Rooster:
    """Alle vrijwilligers, en wie er op welke dienst staat. Vragen over het rooster beantwoord je hier."""

    # Per dienst-id de id's van de vrijwilligers.
    plekken: dict[str, list[int]] = field(default_factory=dict)
    vrijwilligers: Sequence[Vrijwilliger] = ()

    def ingeroosterd(self, dienst: Dienst) -> list[Vrijwilliger]:
        met_id = {vrijwilliger.id: vrijwilliger for vrijwilliger in self.vrijwilligers}
        return [met_id[vrijwilliger_id] for vrijwilliger_id in self.plekken.get(dienst.id, [])]

    def bezet(self, dienst: Dienst) -> int:
        return len(self.plekken.get(dienst.id, []))

    def vrij(self, dienst: Dienst) -> int:
        return dienst.aantal_nodig - self.bezet(dienst)

    def totaal_nodig(self) -> int:
        return sum(dienst.aantal_nodig for dienst in DIENSTEN)

    def totaal_vrij(self) -> int:
        return sum(self.vrij(dienst) for dienst in DIENSTEN)

    def per_dag(self) -> dict[str, list[DienstStand]]:
        """Per dag de diensten op volgorde, met wie er staat, hoeveel plekken er vrij zijn en hoeveel mensen kunnen."""
        dagen: dict[str, list[DienstStand]] = {}
        for dienst in op_volgorde(DIENSTEN):
            stand: DienstStand = {
                "dienst": dienst,
                "ingeroosterd": self.ingeroosterd(dienst),
                "vrij": self.vrij(dienst),
                "kunnen": aantal_dat_kan(dienst, self.vrijwilligers, self),
            }
            dagen.setdefault(dienst.dag_en_datum, []).append(stand)
        return dagen

    def zonder_geboortedatum(self) -> list[Vrijwilliger]:
        return [vrijwilliger for vrijwilliger in self.vrijwilligers if vrijwilliger.geboortedatum is None]

    def diensten_van(self, vrijwilliger: Vrijwilliger) -> list[Dienst]:
        return [dienst for dienst in DIENSTEN if vrijwilliger.id in self.plekken.get(dienst.id, [])]

    def uren_van(self, vrijwilliger: Vrijwilliger) -> int:
        return sum(dienst.uren for dienst in self.diensten_van(vrijwilliger))

    def beoordeel(self, vrijwilliger: Vrijwilliger, dienst: Dienst) -> Beoordeling:
        if vrijwilliger.id in self.plekken.get(dienst.id, []):
            return Beoordeling(INGEROOSTERD, "Staat op deze dienst")
        return beoordeel(vrijwilliger, dienst, self.bezet(dienst), self.diensten_van(vrijwilliger))

    def beoordelingen_van(self, vrijwilliger: Vrijwilliger) -> list[tuple[Dienst, Beoordeling]]:
        return [(dienst, self.beoordeel(vrijwilliger, dienst)) for dienst in DIENSTEN]

    def indeling_voor(self, dienst: Dienst) -> list[IndelingRegel]:
        return indeling(dienst, self.vrijwilligers, self)


def indeling(dienst: Dienst, vrijwilligers: Sequence[Vrijwilliger], rooster: Rooster) -> list[IndelingRegel]:
    resultaten: list[IndelingRegel] = []
    for vrijwilliger in vrijwilligers:
        uitkomst, reden = rooster.beoordeel(vrijwilliger, dienst)
        aan_te_vullen = uitkomst == ONVOLDOENDE_INFORMATIE or ehbo_ontbreekt(vrijwilliger, dienst)
        resultaten.append(
            {"vrijwilliger": vrijwilliger, "uitkomst": uitkomst, "reden": reden, "aan_te_vullen": aan_te_vullen}
        )
    return resultaten


def telling(dienst: Dienst, vrijwilligers: Sequence[Vrijwilliger], rooster: Rooster) -> dict[str, int]:
    aantallen = {INGEROOSTERD: 0, KAN_INGEDEELD_WORDEN: 0, ONVOLDOENDE_INFORMATIE: 0, KAN_NIET: 0}
    for resultaat in indeling(dienst, vrijwilligers, rooster):
        aantallen[resultaat["uitkomst"]] += 1
    return aantallen


def aantal_dat_kan(dienst: Dienst, vrijwilligers: Sequence[Vrijwilliger], rooster: Rooster) -> int:
    return telling(dienst, vrijwilligers, rooster)[KAN_INGEDEELD_WORDEN]


def voorstel(rooster: Rooster) -> list[tuple[Dienst, Vrijwilliger]]:
    """Vult de lastigste dienst eerst, telkens met wie de minste uren heeft. Het rooster zelf verandert niet."""
    concept = Rooster(
        {dienst_id: list(plekken) for dienst_id, plekken in rooster.plekken.items()}, rooster.vrijwilligers
    )
    paren: list[tuple[Dienst, Vrijwilliger]] = []
    while True:
        opties: list[tuple[int, Dienst, list[Vrijwilliger]]] = []
        for dienst in DIENSTEN:
            kandidaten = [
                vrijwilliger for vrijwilliger in concept.vrijwilligers if concept.beoordeel(vrijwilliger, dienst).kan
            ]
            if kandidaten:
                opties.append((len(kandidaten) - concept.vrij(dienst), dienst, kandidaten))
        if not opties:
            return paren
        _, dienst, kandidaten = min(opties, key=lambda optie: optie[0])
        gekozen = min(kandidaten, key=lambda vrijwilliger: (concept.uren_van(vrijwilliger), vrijwilliger.naam))
        concept.plekken.setdefault(dienst.id, []).append(gekozen.id)
        paren.append((dienst, gekozen))
