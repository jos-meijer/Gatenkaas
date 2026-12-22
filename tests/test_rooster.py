import pytest

from models import Vrijwilliger
from regels.diensten import DIENSTEN, dienst_met_id
from regels.indeling import Rooster, voorstel
from tests.conftest import geboren_bij_leeftijd


def mens(nummer: int, naam: str, leeftijd: int | None = 22) -> Vrijwilliger:
    geboortedatum = None if leeftijd is None else geboren_bij_leeftijd(leeftijd)
    return Vrijwilliger(
        id=nummer, naam=naam, email="nep@voorbeeld.nl", team="bar", geboortedatum=geboortedatum, ehbo="nee"
    )


@pytest.fixture
def rooster() -> Rooster:
    mensen = [mens(1, "Daan"), mens(2, "Joep", leeftijd=None), mens(3, "Sanne"), mens(4, "Milan", leeftijd=17)]
    return Rooster({"bar-zondag": [3]}, mensen)


def test_rooster_weet_wie_er_op_een_dienst_staat(rooster: Rooster):
    dienst = dienst_met_id("bar-zondag")
    assert dienst
    assert [vrijwilliger.naam for vrijwilliger in rooster.ingeroosterd(dienst)] == ["Sanne"]


def test_per_dag_toont_wie_er_staat_hoeveel_er_vrij_is_en_wie_er_kan(rooster: Rooster):
    bar, _afbouw = rooster.per_dag()["zondag 20 juni"]

    assert [vrijwilliger.naam for vrijwilliger in bar["ingeroosterd"]] == ["Sanne"]
    assert bar["vrij"] == 1
    assert bar["kunnen"] == 1


def test_per_dag_bevat_elke_dienst_op_volgorde_van_tijd():
    diensten = [stand["dienst"] for standen in Rooster().per_dag().values() for stand in standen]

    assert set(diensten) == set(DIENSTEN)
    assert [dienst.begin for dienst in diensten] == sorted(dienst.begin for dienst in DIENSTEN)


def test_inroosteren_maakt_een_plek_minder_vrij(rooster: Rooster):
    assert Rooster().totaal_vrij() == rooster.totaal_nodig()
    assert rooster.totaal_vrij() == rooster.totaal_nodig() - 1


def test_rooster_weet_wie_nog_een_geboortedatum_mist(rooster: Rooster):
    assert [vrijwilliger.naam for vrijwilliger in rooster.zonder_geboortedatum()] == ["Joep"]


def test_voorstel_verandert_het_rooster_zelf_niet(rooster: Rooster):
    assert voorstel(rooster)
    assert rooster.plekken == {"bar-zondag": [3]}
