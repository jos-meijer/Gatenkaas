from dataclasses import dataclass


@dataclass
class Dienst:
    naam: str
    minimale_leeftijd: int
    ehbo_nodig: bool
    status: str
    dag: str = ""
    tijd: str = ""

    @property
    def id(self) -> str:
        return self.naam.lower().replace(" ", "-")

    @property
    def wanneer(self) -> str:
        return f"{self.dag} {self.tijd}".strip()


DIENSTEN: list[Dienst] = [
    Dienst("Opbouw donderdag", 16, False, "open", "donderdag", "09:00 - 17:00"),
    Dienst("Bar vrijdagavond", 18, False, "open", "vrijdag", "20:00 - 02:00"),
    Dienst("Kassa zaterdag", 16, False, "open", "zaterdag", "11:00 - 19:00"),
    Dienst("EHBO-post zaterdag", 18, True, "open", "zaterdag", "12:00 - 00:00"),
    Dienst("Afbouw zondag", 16, False, "vol", "zondag", "10:00 - 16:00"),
]


def dienst_met_id(dienst_id: str) -> Dienst | None:
    for dienst in DIENSTEN:
        if dienst.id == dienst_id:
            return dienst
    return None
