import pytest
from httpx import AsyncClient

from regels.plakken import lees_plaktekst
from tests.conftest import voeg_vrijwilliger_toe


def rij(nummer: int, email: str | None = None) -> str:
    adres = f"mens{nummer}@voorbeeld.nl" if email is None else email
    return f"Mens {nummer}\t{adres}\tBar\t31-12-1998\tJa"


async def controleer(client: AsyncClient, tekst: str) -> dict:
    response = await client.post("/api/vrijwilligers/plakken/controle", json={"tekst": tekst})
    assert response.status_code == 200, response.text
    return response.json()


def test_rij_uit_excel_wordt_gelezen():
    assert lees_plaktekst(rij(1)) == [
        {
            "naam": "Mens 1",
            "email": "mens1@voorbeeld.nl",
            "team": "Bar",
            "geboortedatum": "1998-12-31",
            "ehbo": "ja",
        }
    ]


def test_kolomnamen_bepalen_de_volgorde():
    [gegevens] = lees_plaktekst("Team;E-mailadres;Schoenmaat;Naam\nbar;sanne@voorbeeld.nl;39;Sanne")

    assert (gegevens["naam"], gegevens["email"], gegevens["team"]) == ("Sanne", "sanne@voorbeeld.nl", "bar")


def test_lege_datum_en_leeg_diploma_mogen():
    [gegevens] = lees_plaktekst("Sanne\tsanne@voorbeeld.nl\tbar")

    assert gegevens["geboortedatum"] is None
    assert gegevens["ehbo"] == "onbekend"


@pytest.mark.anyio
async def test_een_foute_rij_houdt_de_andere_negen_niet_tegen(client: AsyncClient):
    tekst = "\n".join([rij(1, email=""), *[rij(nummer) for nummer in range(2, 11)]])

    controle = await controleer(client, tekst)
    opgeslagen_na_controle = (await client.get("/api/vrijwilligers")).json()
    response = await client.post("/api/vrijwilligers/plakken", json={"tekst": tekst})

    assert controle["aantal_goed"] == 9
    assert controle["rijen"][0]["fouten"] == ["E-mailadres: Vul dit veld in."]
    assert opgeslagen_na_controle == []
    assert response.status_code == 201
    assert len((await client.get("/api/vrijwilligers")).json()) == 9


@pytest.mark.anyio
@pytest.mark.parametrize(
    ("tekst", "melding"),
    [
        ("Sanne\tsanne@voorbeeld.nl\tcatering", "Team: catering bestaat niet."),
        ("Sanne\tsanne@voorbeeld.nl\tbar\t31-02-1998", "Geboortedatum: Vul een geldige datum in."),
        ("Sanne\tsanne@voorbeeld.nl\tbar\t\tmisschien", "EHBO-diploma: Kies een van de mogelijkheden."),
    ],
)
async def test_foute_rij_zegt_wat_er_mis_is(client: AsyncClient, tekst: str, melding: str):
    controle = await controleer(client, tekst)

    assert controle["rijen"][0]["fouten"] == [melding]


@pytest.mark.anyio
async def test_wie_er_al_in_staat_wordt_overgeslagen(client: AsyncClient):
    await voeg_vrijwilliger_toe(client, naam="Mens 1", email="mens1@voorbeeld.nl")

    controle = await controleer(client, f"{rij(1)}\n{rij(2)}\n{rij(2)}")

    assert [regel["fouten"] for regel in controle["rijen"]] == [["Staat er al in."], [], ["Staat er al in."]]


@pytest.mark.anyio
async def test_ontbrekende_kolom_wordt_genoemd(client: AsyncClient):
    response = await client.post("/api/vrijwilligers/plakken/controle", json={"tekst": "Naam\tTeam\nSanne\tbar"})

    assert response.status_code == 422
    assert response.json()["detail"][0]["msg"] == "Deze kolom ontbreekt: e-mailadres."
