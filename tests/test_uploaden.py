import io
from datetime import datetime

import pytest
from httpx import AsyncClient
from openpyxl import Workbook

from regels.uploaden import lees_bestand
from tests.conftest import voeg_vrijwilliger_toe


def rij(nummer: int, email: str | None = None) -> str:
    adres = f"mens{nummer}@voorbeeld.nl" if email is None else email
    return f"Mens {nummer};{adres};Bar;31-12-1998;Ja"


def excel(*rijen: list, tweede_tabblad: list | None = None) -> bytes:
    werkmap = Workbook()
    blad = werkmap.worksheets[0]
    for cellen in rijen:
        blad.append(cellen)
    if tweede_tabblad:
        werkmap.create_sheet("Oud").append(tweede_tabblad)
    bestand = io.BytesIO()
    werkmap.save(bestand)
    return bestand.getvalue()


def bestand(inhoud: str | bytes, naam: str = "lijst.csv") -> dict:
    return {"bestand": (naam, inhoud if isinstance(inhoud, bytes) else inhoud.encode())}


async def controleer(client: AsyncClient, inhoud: str | bytes, naam: str = "lijst.csv") -> dict:
    response = await client.post("/api/vrijwilligers/uploaden/controle", files=bestand(inhoud, naam))
    assert response.status_code == 200, response.text
    return response.json()


def test_rij_uit_csv_wordt_gelezen():
    assert lees_bestand("lijst.csv", rij(1).encode()) == [
        {
            "naam": "Mens 1",
            "email": "mens1@voorbeeld.nl",
            "team": "Bar",
            "geboortedatum": "1998-12-31",
            "ehbo": "ja",
        }
    ]


def test_rij_uit_excel_wordt_gelezen():
    inhoud = excel(
        ["Naam", "E-mailadres", "Team", "Geboortedatum", "EHBO-diploma"],
        ["Mens 1", "mens1@voorbeeld.nl", "Bar", datetime(1998, 12, 31), "Ja"],
    )

    assert lees_bestand("lijst.xlsx", inhoud) == lees_bestand("lijst.csv", rij(1).encode())


def test_bij_excel_telt_het_eerste_tabblad():
    inhoud = excel(["Sanne", "sanne@voorbeeld.nl", "bar"], tweede_tabblad=["Oud", "oud@voorbeeld.nl", "bar"])

    assert [gegevens["naam"] for gegevens in lees_bestand("LIJST.XLSX", inhoud)] == ["Sanne"]


@pytest.mark.parametrize("codering", ["utf-8", "utf-8-sig", "cp1252"])
def test_namen_met_accenten_komen_goed_over(codering: str):
    [gegevens] = lees_bestand("lijst.csv", "Naam;Email;Team\nZoë Çelik;zoe@voorbeeld.nl;bar".encode(codering))

    assert gegevens["naam"] == "Zoë Çelik"


@pytest.mark.parametrize("scheiding", [";", ",", "\t"])
def test_csv_mag_elk_gewoon_scheidingsteken_hebben(scheiding: str):
    [gegevens] = lees_bestand("lijst.csv", scheiding.join(["Sanne", "sanne@voorbeeld.nl", "bar"]).encode())

    assert (gegevens["naam"], gegevens["team"]) == ("Sanne", "bar")


def test_kolomnamen_bepalen_de_volgorde():
    [gegevens] = lees_bestand("lijst.csv", b"Team;E-mailadres;Schoenmaat;Naam\nbar;sanne@voorbeeld.nl;39;Sanne")

    assert (gegevens["naam"], gegevens["email"], gegevens["team"]) == ("Sanne", "sanne@voorbeeld.nl", "bar")


def test_lege_datum_en_leeg_diploma_mogen():
    [gegevens] = lees_bestand("lijst.csv", b"Sanne;sanne@voorbeeld.nl;bar")

    assert gegevens["geboortedatum"] is None
    assert gegevens["ehbo"] == "onbekend"


@pytest.mark.anyio
async def test_een_foute_rij_houdt_de_andere_negen_niet_tegen(client: AsyncClient):
    tekst = "\n".join([rij(1, email=""), *[rij(nummer) for nummer in range(2, 11)]])

    controle = await controleer(client, tekst)
    opgeslagen_na_controle = (await client.get("/api/vrijwilligers")).json()
    response = await client.post("/api/vrijwilligers/uploaden", files=bestand(tekst))

    assert controle["aantal_goed"] == 9
    assert controle["rijen"][0]["fouten"] == ["E-mailadres: Vul dit veld in."]
    assert opgeslagen_na_controle == []
    assert response.status_code == 201
    assert len((await client.get("/api/vrijwilligers")).json()) == 9


@pytest.mark.anyio
@pytest.mark.parametrize(
    ("tekst", "melding"),
    [
        ("Sanne;sanne@voorbeeld.nl;catering", "Team: catering bestaat niet."),
        ("Sanne;sanne@voorbeeld.nl;bar;31-02-1998", "Geboortedatum: Vul een geldige datum in."),
        ("Sanne;sanne@voorbeeld.nl;bar;;misschien", "EHBO-diploma: Kies een van de mogelijkheden."),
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
@pytest.mark.parametrize(
    ("naam", "inhoud", "melding"),
    [
        ("lijst.csv", b"Naam;Team\nSanne;bar", "Deze kolom ontbreekt: e-mailadres."),
        ("lijst.csv", b"\n;;\n", "Dit bestand is leeg."),
        ("lijst.pdf", b"%PDF-1.7", "Kies een Excel-bestand (.xlsx) of een csv-bestand (.csv)."),
        ("lijst.xls", b"\xd0\xcf\x11\xe0", "Kies een Excel-bestand (.xlsx) of een csv-bestand (.csv)."),
        ("lijst.csv", b"x" * 2_000_001, "Dit bestand is te groot. Het mag hooguit 2 MB zijn."),
        ("lijst.csv", b"Sanne\n" * 2001, "Dit bestand heeft te veel rijen. Er kunnen er hooguit 2000 tegelijk."),
        (
            "lijst.xlsx",
            b"geen echt Excel-bestand",
            "Dit Excel-bestand kan niet worden gelezen. Haal een wachtwoord eraf, of bewaar het opnieuw als .xlsx.",
        ),
    ],
)
async def test_onbruikbaar_bestand_geeft_een_duidelijke_melding(
    client: AsyncClient, naam: str, inhoud: bytes, melding: str
):
    response = await client.post("/api/vrijwilligers/uploaden/controle", files=bestand(inhoud, naam))

    assert response.status_code == 422
    assert response.json()["detail"][0]["msg"] == melding
