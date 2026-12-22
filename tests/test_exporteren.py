import csv

import pytest
from httpx import AsyncClient

from tests.conftest import voeg_vrijwilliger_toe

PAD = "/api/diensten/export"


async def rijen_van(client: AsyncClient, dienst: str) -> list[dict[str, str]]:
    response = await client.get(PAD)
    assert response.status_code == 200
    rijen = csv.DictReader(response.content.decode("utf-8-sig").splitlines(), delimiter=";")
    return [rij for rij in rijen if rij["Dienst"] == dienst]


async def zet_op_opbouw(client: AsyncClient, naam: str) -> None:
    vrijwilliger = await voeg_vrijwilliger_toe(client, naam=naam)
    response = await client.post(
        "/api/diensten/opbouw-donderdag/inroosteringen", json={"vrijwilliger_id": vrijwilliger["id"]}
    )
    assert response.status_code == 201


@pytest.mark.anyio
async def test_export_heeft_een_rij_per_plek(client: AsyncClient):
    await zet_op_opbouw(client, "Daan")
    await zet_op_opbouw(client, "Zoë")

    rijen = await rijen_van(client, "Opbouw donderdag")

    assert [rij["Naam"] for rij in rijen] == ["Daan", "Zoë", "Nog vrij"]
    assert rijen[0] == {
        "Datum": "17-06-2027",
        "Begin": "09:00",
        "Einde": "17:00",
        "Dienst": "Opbouw donderdag",
        "Naam": "Daan",
        "Team": "Bar",
    }


@pytest.mark.anyio
async def test_export_opent_goed_in_excel(client: AsyncClient):
    response = await client.get(PAD)

    assert response.content.startswith(b"\xef\xbb\xbfDatum;Begin;")
    assert response.headers["content-type"].startswith("text/csv")
    assert response.headers["content-disposition"] == 'attachment; filename="rooster.csv"'


@pytest.mark.anyio
async def test_export_bevat_geen_emailadres_of_geboortedatum(client: AsyncClient):
    await zet_op_opbouw(client, "Daan")

    tekst = (await client.get(PAD)).text

    assert "sanne@voorbeeld.nl" not in tekst
    assert "2005" not in tekst


@pytest.mark.anyio
@pytest.mark.parametrize("teken", ["=", "+", "-", "@"])
async def test_naam_wordt_in_excel_geen_formule(client: AsyncClient, teken: str):
    await zet_op_opbouw(client, f"{teken}1+1")

    [eerste, *_] = await rijen_van(client, "Opbouw donderdag")

    assert eerste["Naam"] == f"'{teken}1+1"
