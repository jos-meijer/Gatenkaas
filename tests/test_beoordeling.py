from pathlib import Path

import pytest
from httpx import AsyncClient

from models import Vrijwilliger
from regels.diensten import Dienst, dienst_met_id
from regels.indeling import INGEROOSTERD, KAN_INGEDEELD_WORDEN, KAN_NIET, ONVOLDOENDE_INFORMATIE, Rooster
from tests.conftest import geboren_bij_leeftijd, voeg_vrijwilliger_toe


def dienst(dienst_id: str) -> Dienst:
    gevonden = dienst_met_id(dienst_id)
    assert gevonden
    return gevonden


def mens(leeftijd: int | None = 30, ehbo: str = "nee") -> Vrijwilliger:
    geboortedatum = None if leeftijd is None else geboren_bij_leeftijd(leeftijd)
    return Vrijwilliger(
        id=1, naam="Sanne", email="nep@voorbeeld.nl", team="bar", geboortedatum=geboortedatum, ehbo=ehbo
    )


def test_beoordeling_zegt_of_iemand_kan():
    assert Rooster().beoordeel(mens(leeftijd=18), dienst("bar-zondag")).kan
    assert not Rooster().beoordeel(mens(leeftijd=17), dienst("bar-zondag")).kan


def test_wie_al_op_de_dienst_staat_kan_er_niet_nog_een_keer_op():
    assert not Rooster({"bar-zondag": [1]}).beoordeel(mens(), dienst("bar-zondag")).kan


@pytest.mark.parametrize(
    ("vrijwilliger", "dienst_id", "verwacht"),
    [
        (mens(leeftijd=None), "bar-zondag", True),
        (mens(ehbo="onbekend"), "ehbo-post-zaterdag", True),
        (mens(ehbo="onbekend"), "bar-zondag", False),
        (mens(ehbo="nee"), "ehbo-post-zaterdag", False),
        (mens(leeftijd=17), "bar-zondag", False),
    ],
)
def test_indeling_zegt_of_er_iets_aan_te_vullen_is(vrijwilliger: Vrijwilliger, dienst_id: str, verwacht: bool):
    [regel] = Rooster(vrijwilligers=[vrijwilliger]).indeling_voor(dienst(dienst_id))

    assert regel["aan_te_vullen"] == verwacht


@pytest.mark.anyio
async def test_api_zegt_per_dienst_of_iemand_kan(client: AsyncClient):
    milan = await voeg_vrijwilliger_toe(client, naam="Milan", leeftijd=17)

    beoordelingen = (await client.get(f"/api/vrijwilligers/{milan['id']}/diensten")).json()

    kan = {beoordeling["dienst_id"]: beoordeling["kan"] for beoordeling in beoordelingen}
    assert kan["kassa-zaterdag"] is True
    assert kan["bar-zondag"] is False


@pytest.mark.parametrize("uitkomst", [INGEROOSTERD, KAN_INGEDEELD_WORDEN, KAN_NIET, ONVOLDOENDE_INFORMATIE])
def test_javascript_vergelijkt_geen_teksten_van_uitkomsten(uitkomst: str):
    for bestand in Path("static/js").glob("*.js"):
        assert f'"{uitkomst}"' not in bestand.read_text(encoding="utf-8"), bestand
