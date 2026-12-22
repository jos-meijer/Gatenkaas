import re

import pytest
from httpx import AsyncClient

from regels.diensten import DIENSTEN
from tests.conftest import voeg_vrijwilliger_toe


async def overzicht(client: AsyncClient) -> str:
    response = await client.get("/")
    return re.sub(r"<[^>]+>", "", response.text)


@pytest.mark.anyio
async def test_overzicht_toont_per_dag_hoeveel_plekken_er_vrij_zijn(client: AsyncClient):
    nodig = sum(dienst.aantal_nodig for dienst in DIENSTEN if dienst.dag == "donderdag")

    assert f"Donderdag 17 juni {nodig} vrij" in await overzicht(client)


@pytest.mark.anyio
async def test_overzicht_toont_wie_nog_een_geboortedatum_mist(client: AsyncClient):
    joep = await voeg_vrijwilliger_toe(client, naam="Joep", geboortedatum=None)
    await voeg_vrijwilliger_toe(client, naam="Sanne")

    pagina = (await client.get("/")).text

    assert f"/vrijwilligers/{joep['id']}" in pagina
    assert "Gegevens ontbreken (1)" in pagina
    assert "Sanne" not in pagina


@pytest.mark.anyio
async def test_volle_dienst_staat_niet_meer_op_het_overzicht(client: AsyncClient):
    dienst = DIENSTEN[0]
    assert f"/diensten/{dienst.id}" in (await client.get("/")).text
    for nummer in range(dienst.aantal_nodig):
        vrijwilliger = await voeg_vrijwilliger_toe(client, naam=f"Mens {nummer}", ehbo="ja")
        response = await client.post(
            f"/api/diensten/{dienst.id}/inroosteringen", json={"vrijwilliger_id": vrijwilliger["id"]}
        )
        assert response.status_code == 201

    assert f"/diensten/{dienst.id}" not in (await client.get("/")).text


@pytest.mark.anyio
async def test_menu_heeft_overzicht_rooster_vrijwilligers_en_teams(client: AsyncClient):
    menu = (await client.get("/")).text.split("Hoofdmenu")[1].split("</nav>")[0]

    assert re.findall(r">(\w+)</a>", menu) == ["Overzicht", "Rooster", "Vrijwilligers", "Teams"]
