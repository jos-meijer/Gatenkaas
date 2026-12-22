import pytest
from httpx import AsyncClient, Response

from tests.conftest import geboren_bij_leeftijd, voeg_vrijwilliger_toe


async def rooster_in(client: AsyncClient, dienst_id: str, vrijwilliger: dict) -> Response:
    return await client.post(f"/api/diensten/{dienst_id}/inroosteringen", json={"vrijwilliger_id": vrijwilliger["id"]})


async def uitkomst(client: AsyncClient, dienst_id: str, vrijwilliger: dict) -> str:
    response = await client.get(f"/api/vrijwilligers/{vrijwilliger['id']}/diensten")
    return {beoordeling["dienst_id"]: beoordeling["uitkomst"] for beoordeling in response.json()}[dienst_id]


async def wijzig(client: AsyncClient, vrijwilliger: dict, bevestigd: bool = False, **gegevens) -> Response:
    url = f"/api/vrijwilligers/{vrijwilliger['id']}"
    return await client.put(url, params={"bevestigd": bevestigd}, json=vrijwilliger | gegevens)


@pytest.mark.anyio
async def test_startpagina_toont_hoeveel_mensen_er_zijn_ingeroosterd(client: AsyncClient):
    sanne = await voeg_vrijwilliger_toe(client, naam="Sanne")
    await rooster_in(client, "bar-vrijdagavond", sanne)

    response = await client.get("/rooster")

    assert "1 van 3 ingeroosterd" in response.text


@pytest.mark.anyio
async def test_vrijwilliger_inroosteren(client: AsyncClient):
    sanne = await voeg_vrijwilliger_toe(client, naam="Sanne")

    response = await rooster_in(client, "bar-vrijdagavond", sanne)

    assert response.status_code == 201
    assert response.json()["dienst"] == "Bar vrijdagavond"
    assert await uitkomst(client, "bar-vrijdagavond", sanne) == "Ingeroosterd"


@pytest.mark.anyio
async def test_wie_niet_voldoet_wordt_geweigerd_met_de_reden(client: AsyncClient):
    milan = await voeg_vrijwilliger_toe(client, naam="Milan", leeftijd=17)

    response = await rooster_in(client, "bar-vrijdagavond", milan)

    assert response.status_code == 409
    assert "minstens 18" in response.json()["detail"]


@pytest.mark.anyio
async def test_dezelfde_vrijwilliger_staat_niet_twee_keer_op_een_dienst(client: AsyncClient):
    sanne = await voeg_vrijwilliger_toe(client)
    await rooster_in(client, "bar-vrijdagavond", sanne)

    assert (await rooster_in(client, "bar-vrijdagavond", sanne)).status_code == 409


@pytest.mark.anyio
async def test_volle_dienst_neemt_niemand_meer_aan(client: AsyncClient):
    eerste, tweede = [await voeg_vrijwilliger_toe(client, naam=naam) for naam in ("Sanne", "Noor")]
    await rooster_in(client, "informatie-zaterdag", eerste)

    response = await rooster_in(client, "informatie-zaterdag", tweede)

    assert response.status_code == 409
    assert "vol" in response.json()["detail"]


@pytest.mark.anyio
async def test_overlappende_dienst_wordt_geweigerd_met_de_andere_dienst(client: AsyncClient):
    lotte = await voeg_vrijwilliger_toe(client, ehbo="ja")
    await rooster_in(client, "kassa-zaterdag", lotte)

    response = await rooster_in(client, "ehbo-post-zaterdag", lotte)

    assert response.status_code == 409
    assert "Kassa zaterdag" in response.json()["detail"]


@pytest.mark.anyio
async def test_van_de_dienst_halen_maakt_de_plek_vrij(client: AsyncClient):
    sanne = await voeg_vrijwilliger_toe(client)
    await rooster_in(client, "informatie-zaterdag", sanne)

    response = await client.delete(f"/api/diensten/informatie-zaterdag/inroosteringen/{sanne['id']}")

    assert response.status_code == 204
    assert await uitkomst(client, "informatie-zaterdag", sanne) == "Kan ingedeeld worden"


@pytest.mark.anyio
async def test_van_een_dienst_halen_waar_iemand_niet_op_staat_geeft_404(client: AsyncClient):
    sanne = await voeg_vrijwilliger_toe(client)

    response = await client.delete(f"/api/diensten/informatie-zaterdag/inroosteringen/{sanne['id']}")

    assert response.status_code == 404


@pytest.mark.anyio
async def test_onbekende_dienst_of_vrijwilliger_inroosteren_geeft_404(client: AsyncClient):
    sanne = await voeg_vrijwilliger_toe(client)

    assert (await rooster_in(client, "bestaat-niet", sanne)).status_code == 404
    assert (await rooster_in(client, "bar-vrijdagavond", {"id": 999})).status_code == 404


@pytest.mark.anyio
async def test_na_het_aanvullen_van_de_geboortedatum_kan_iemand_worden_ingeroosterd(client: AsyncClient):
    joep = await voeg_vrijwilliger_toe(client, geboortedatum=None)
    assert await uitkomst(client, "bar-vrijdagavond", joep) == "Onvoldoende informatie"

    response = await wijzig(client, joep, geboortedatum="2000-01-01")

    assert response.status_code == 200
    assert await uitkomst(client, "bar-vrijdagavond", joep) == "Kan ingedeeld worden"


@pytest.mark.anyio
async def test_wijziging_waardoor_iemand_van_een_dienst_gaat_vraagt_eerst_bevestiging(client: AsyncClient):
    sanne = await voeg_vrijwilliger_toe(client)
    await rooster_in(client, "bar-vrijdagavond", sanne)

    response = await wijzig(client, sanne, geboortedatum=geboren_bij_leeftijd(17).isoformat())

    assert response.status_code == 409
    assert "Bar vrijdagavond: Is dan 17" in response.json()["detail"]["melding"]
    assert (await client.get(f"/api/vrijwilligers/{sanne['id']}")).json() == sanne
    assert await uitkomst(client, "bar-vrijdagavond", sanne) == "Ingeroosterd"


@pytest.mark.anyio
async def test_na_bevestiging_is_de_plek_vrij_van_wie_niet_meer_voldoet(client: AsyncClient):
    sanne = await voeg_vrijwilliger_toe(client)
    await rooster_in(client, "bar-vrijdagavond", sanne)
    await rooster_in(client, "opbouw-donderdag", sanne)

    response = await wijzig(client, sanne, bevestigd=True, geboortedatum=geboren_bij_leeftijd(17).isoformat())

    assert response.status_code == 200
    assert await uitkomst(client, "bar-vrijdagavond", sanne) == "Kan niet"
    assert await uitkomst(client, "opbouw-donderdag", sanne) == "Ingeroosterd"


@pytest.mark.anyio
async def test_wijzigen_naar_een_onbekend_team_wordt_geweigerd(client: AsyncClient):
    sanne = await voeg_vrijwilliger_toe(client)

    assert (await wijzig(client, sanne, team="catering")).status_code == 422


@pytest.mark.anyio
async def test_verwijderde_vrijwilliger_staat_niet_meer_op_het_rooster(client: AsyncClient):
    sanne = await voeg_vrijwilliger_toe(client)
    await rooster_in(client, "bar-vrijdagavond", sanne)

    await client.delete(f"/api/vrijwilligers/{sanne['id']}")

    response = await client.get("/rooster")
    assert response.status_code == 200
    assert "1 van 3 ingeroosterd" not in response.text
