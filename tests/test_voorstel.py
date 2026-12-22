import pytest
from httpx import AsyncClient

from tests.conftest import voeg_vrijwilliger_toe


@pytest.mark.anyio
async def test_voorstel_kan_helemaal_worden_overgenomen(client: AsyncClient):
    for nummer in range(6):
        await voeg_vrijwilliger_toe(client, naam=f"Persoon {nummer}", leeftijd=30, ehbo="ja" if nummer < 2 else "nee")

    voorstel = (await client.get("/api/diensten/voorstel")).json()

    assert voorstel
    for plek in voorstel:
        response = await client.post(
            f"/api/diensten/{plek['dienst_id']}/inroosteringen", json={"vrijwilliger_id": plek["vrijwilliger_id"]}
        )
        assert response.status_code == 201
    assert (await client.get("/api/diensten/voorstel")).json() == []


@pytest.mark.anyio
async def test_voorstel_slaat_niets_op(client: AsyncClient):
    await voeg_vrijwilliger_toe(client, naam="Sanne", leeftijd=22)

    eerste = (await client.get("/api/diensten/voorstel")).json()
    tweede = (await client.get("/api/diensten/voorstel")).json()

    assert eerste == tweede != []


@pytest.mark.anyio
async def test_voorstel_verdeelt_de_uren(client: AsyncClient):
    await voeg_vrijwilliger_toe(client, naam="Sanne", leeftijd=22)
    await voeg_vrijwilliger_toe(client, naam="Lotte", leeftijd=22)

    voorstel = (await client.get("/api/diensten/voorstel")).json()

    assert {plek["vrijwilliger"] for plek in voorstel[:2]} == {"Sanne", "Lotte"}


@pytest.mark.anyio
async def test_voorstel_houdt_zich_aan_de_leeftijd(client: AsyncClient):
    await voeg_vrijwilliger_toe(client, naam="Milan", leeftijd=17)

    voorstel = (await client.get("/api/diensten/voorstel")).json()

    assert voorstel
    assert not [plek for plek in voorstel if plek["dienst_id"].startswith(("bar", "ehbo"))]
