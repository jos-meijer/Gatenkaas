import pytest
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from regels.indeling import REGELS
from tests.conftest import voeg_vrijwilliger_toe


@pytest.mark.anyio
@pytest.mark.parametrize("pad", ["/", "/diensten/bar-vrijdagavond", "/vrijwilligers", "/teams/bar"])
async def test_pagina_laadt(client: AsyncClient, pad: str):
    response = await client.get(pad)

    assert response.status_code == 200
    assert "Gatenkaas" in response.text


@pytest.mark.anyio
async def test_vrijwilligerpagina_toont_naam(client: AsyncClient):
    nieuw = await voeg_vrijwilliger_toe(client, naam="Milan Visser")

    response = await client.get(f"/vrijwilligers/{nieuw['id']}")

    assert "Milan Visser" in response.text


@pytest.mark.anyio
async def test_dienstpagina_deelt_vrijwilligers_in(client: AsyncClient):
    await voeg_vrijwilliger_toe(client, naam="Milan Visser", leeftijd=17)

    response = await client.get("/diensten/bar-vrijdagavond")

    assert "Milan Visser" in response.text
    assert "Voor deze dienst moet je minstens 18 zijn" in response.text


@pytest.mark.anyio
async def test_teams_stuurt_door_naar_eerste_team(client: AsyncClient):
    response = await client.get("/teams")

    assert response.status_code == 307
    assert response.headers["location"] == "/teams/bar"


@pytest.mark.anyio
@pytest.mark.parametrize("pad", ["/bestaat-niet", "/diensten/bestaat-niet", "/vrijwilligers/999"])
async def test_onbekende_pagina_toont_foutpagina(client: AsyncClient, pad: str):
    response = await client.get(pad)

    assert response.status_code == 404
    assert "Fout 404" in response.text


@pytest.mark.anyio
async def test_health(client: AsyncClient):
    response = await client.get("/health")

    assert response.json() == {"status": "ok"}


@pytest.mark.anyio
@pytest.mark.parametrize("tabel", ["teams", "vrijwilligers", "inroosteringen"])
async def test_health_meldt_ontbrekende_tabel(client: AsyncClient, db_session: AsyncSession, tabel: str):
    await db_session.execute(text(f"DROP TABLE {tabel}"))

    response = await client.get("/health")

    assert response.status_code == 503
    assert response.json() == {"detail": "Database niet bereikbaar of niet bijgewerkt"}


@pytest.mark.anyio
async def test_startpagina_toont_de_diensten_per_dag(client: AsyncClient):
    await voeg_vrijwilliger_toe(client, naam="Sanne", leeftijd=22)
    await voeg_vrijwilliger_toe(client, naam="Milan", leeftijd=17)

    response = await client.get("/rooster")

    tekst = response.text
    assert tekst.index("Donderdag 17 juni") < tekst.index("Opbouw donderdag") < tekst.index("Vrijdag 18 juni")
    assert "0 van 3 ingeroosterd" in tekst
    assert "1 kan erbij" in tekst


@pytest.mark.anyio
async def test_zijbalk_toont_de_regels_op_volgorde(client: AsyncClient):
    response = await client.get("/rooster")

    posities = [response.text.index(regel) for regel in REGELS]
    assert posities == sorted(posities)


@pytest.mark.anyio
async def test_startpagina_zonder_vrijwilligers_zegt_dat_er_nog_niemand_is(client: AsyncClient):
    response = await client.get("/rooster")

    assert "Er zijn nog geen vrijwilligers aangemeld" in response.text


@pytest.mark.anyio
async def test_browser_controleert_of_de_opmaak_is_gewijzigd(client: AsyncClient):
    pagina = await client.get("/")
    opmaak = await client.get("/static/css/main.css")

    assert "/static/css/main.css?v=" in pagina.text
    assert opmaak.headers["cache-control"] == "no-cache"


@pytest.mark.anyio
async def test_browser_mengt_geen_oude_en_nieuwe_scripts(client: AsyncClient):
    pagina = await client.get("/")

    assert '"/static/js/utils.js": "/static/js/utils.js?v=' in pagina.text
