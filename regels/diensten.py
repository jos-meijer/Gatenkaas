from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, datetime

DAGEN = ["maandag", "dinsdag", "woensdag", "donderdag", "vrijdag", "zaterdag", "zondag"]
MAANDEN = [
    "januari",
    "februari",
    "maart",
    "april",
    "mei",
    "juni",
    "juli",
    "augustus",
    "september",
    "oktober",
    "november",
    "december",
]


@dataclass(frozen=True)
class Dienst:
    naam: str
    minimale_leeftijd: int
    ehbo_nodig: bool
    aantal_nodig: int
    begin: datetime
    einde: datetime

    @property
    def id(self) -> str:
        return self.naam.lower().replace(" ", "-")

    @property
    def datum(self) -> date:
        return self.begin.date()

    @property
    def dag(self) -> str:
        return DAGEN[self.begin.weekday()]

    @property
    def dag_en_datum(self) -> str:
        return f"{self.dag} {self.begin.day} {MAANDEN[self.begin.month - 1]}"

    @property
    def tijd(self) -> str:
        return f"{self.begin:%H:%M} - {self.einde:%H:%M}"

    @property
    def wanneer(self) -> str:
        return f"{self.dag_en_datum}, {self.tijd}"

    @property
    def uren(self) -> int:
        return round((self.einde - self.begin).total_seconds() / 3600)


def juni(dag: int, uur: int) -> datetime:
    return datetime(2027, 6, dag, uur)


DIENSTEN: list[Dienst] = [
    Dienst("Opbouw donderdag", 16, False, 3, juni(17, 9), juni(17, 17)),
    Dienst("Opbouw camping", 16, False, 2, juni(17, 12), juni(17, 20)),
    Dienst("Kassa vrijdag", 16, False, 2, juni(18, 14), juni(18, 22)),
    Dienst("EHBO-post vrijdag", 18, True, 2, juni(18, 18), juni(19, 2)),
    Dienst("Bar vrijdagavond", 18, False, 3, juni(18, 20), juni(19, 2)),
    Dienst("Informatie zaterdag", 16, False, 1, juni(19, 10), juni(19, 16)),
    Dienst("Kassa zaterdag", 16, False, 2, juni(19, 11), juni(19, 19)),
    Dienst("EHBO-post zaterdag", 18, True, 2, juni(19, 12), juni(20, 0)),
    Dienst("Bar zaterdagavond", 18, False, 3, juni(19, 16), juni(20, 0)),
    Dienst("Bar zondag", 18, False, 2, juni(20, 12), juni(20, 18)),
    Dienst("Afbouw zondag", 16, False, 2, juni(20, 16), juni(20, 22)),
]


def dienst_met_id(dienst_id: str) -> Dienst | None:
    for dienst in DIENSTEN:
        if dienst.id == dienst_id:
            return dienst
    return None


def op_volgorde(diensten: Iterable[Dienst]) -> list[Dienst]:
    return sorted(diensten, key=lambda dienst: dienst.begin)


def overlapt(dienst: Dienst, andere: Dienst) -> bool:
    return dienst.begin < andere.einde and andere.begin < dienst.einde
