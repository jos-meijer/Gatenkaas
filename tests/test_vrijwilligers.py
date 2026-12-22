import pytest
from httpx import AsyncClient

from tests.conftest import voeg_vrijwilliger_toe


@pytest.mark.anyio
async def test_lijst_is_eerst_leeg(client: AsyncClient):
    response = await client.get("/api/vrijwilligers")

    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.anyio
async def test_vrijwilliger_toevoegen_en_ophalen(client: AsyncClient):
    nieuw = await voeg_vrijwilliger_toe(client, naam="Milan Visser")

    response = await client.get(f"/api/vrijwilligers/{nieuw['id']}")

    assert response.status_code == 200
    assert response.json()["naam"] == "Milan Visser"


@pytest.mark.anyio
async def test_onbekende_vrijwilliger_geeft_404(client: AsyncClient):
    response = await client.get("/api/vrijwilligers/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Vrijwilliger niet gevonden"


@pytest.mark.anyio
async def test_ongeldig_emailadres_wordt_geweigerd(client: AsyncClient):
    response = await client.post(
        "/api/vrijwilligers",
        json={"naam": "Sanne", "email": "geen-emailadres", "team": "bar"},
    )

    assert response.status_code == 422


@pytest.mark.anyio
async def test_onbekend_team_wordt_geweigerd(client: AsyncClient):
    response = await client.post(
        "/api/vrijwilligers",
        json={"naam": "Sanne", "email": "sanne@voorbeeld.nl", "team": "catering"},
    )

    assert response.status_code == 422


@pytest.mark.anyio
async def test_team_met_hoofdletters_wordt_kleine_letters(client: AsyncClient):
    nieuw = await voeg_vrijwilliger_toe(client, team="Bar")

    assert nieuw["team"] == "bar"


@pytest.mark.anyio
async def test_teamleider_ziet_alleen_eigen_team(client: AsyncClient):
    await voeg_vrijwilliger_toe(client, naam="Bart van de Bar", team="bar")
    await voeg_vrijwilliger_toe(client, naam="Karin van de Kassa", team="kassa")

    response = await client.get("/api/vrijwilligers", params={"team": "bar"})

    namen = [vrijwilliger["naam"] for vrijwilliger in response.json()]
    assert namen == ["Bart van de Bar"]


@pytest.mark.anyio
async def test_diensten_van_een_zeventienjarige(client: AsyncClient):
    nieuw = await voeg_vrijwilliger_toe(client, leeftijd=17)

    response = await client.get(f"/api/vrijwilligers/{nieuw['id']}/diensten")

    uitkomsten = {beoordeling["dienst"]: beoordeling["uitkomst"] for beoordeling in response.json()}
    assert uitkomsten["Bar vrijdagavond"] == "Kan niet"
    assert uitkomsten["Kassa zaterdag"] == "Kan ingedeeld worden"


@pytest.mark.anyio
async def test_naam_van_alleen_spaties_wordt_geweigerd(client: AsyncClient):
    response = await client.post(
        "/api/vrijwilligers",
        json={"naam": "   ", "email": "sanne@voorbeeld.nl", "team": "bar"},
    )

    assert response.status_code == 422


@pytest.mark.anyio
async def test_spaties_rond_de_naam_worden_weggehaald(client: AsyncClient):
    nieuw = await voeg_vrijwilliger_toe(client, naam="  Milan Visser  ")

    assert nieuw["naam"] == "Milan Visser"


@pytest.mark.anyio
@pytest.mark.parametrize(
    ("veld", "waarde", "melding"),
    [
        ("naam", "   ", "Vul dit veld in."),
        ("email", "geen-emailadres", "Dit is geen geldig e-mailadres."),
        ("team", "catering", "Kies een van de mogelijkheden."),
        ("geboortedatum", "31-02-2005", "Vul een geldige datum in."),
        ("geboortedatum", "2999-01-01", "Deze datum ligt in de toekomst."),
        ("geboortedatum", "0099-01-01", "Klopt het jaar? Vul vier cijfers in, zoals 1998."),
        ("ehbo", "misschien", "Kies een van de mogelijkheden."),
    ],
)
async def test_foutmelding_staat_in_het_nederlands_bij_het_veld(client: AsyncClient, veld: str, waarde, melding: str):
    gegevens = {"naam": "Sanne", "email": "sanne@voorbeeld.nl", "team": "bar"} | {veld: waarde}

    response = await client.post("/api/vrijwilligers", json=gegevens)

    assert response.status_code == 422
    fout = response.json()["detail"][0]
    assert fout["loc"][-1] == veld
    assert fout["msg"] == melding


@pytest.mark.anyio
async def test_ontbrekend_veld_is_verplicht(client: AsyncClient):
    response = await client.post("/api/vrijwilligers", json={"naam": "Sanne", "team": "bar"})

    fout = response.json()["detail"][0]
    assert fout["loc"][-1] == "email"
    assert fout["msg"] == "Dit veld is verplicht."


@pytest.mark.anyio
async def test_vrijwilliger_verwijderen(client: AsyncClient):
    nieuw = await voeg_vrijwilliger_toe(client)

    response = await client.delete(f"/api/vrijwilligers/{nieuw['id']}")

    assert response.status_code == 204
    assert (await client.get(f"/api/vrijwilligers/{nieuw['id']}")).status_code == 404


@pytest.mark.anyio
async def test_onbekende_vrijwilliger_verwijderen_geeft_404(client: AsyncClient):
    response = await client.delete("/api/vrijwilligers/999")

    assert response.status_code == 404
