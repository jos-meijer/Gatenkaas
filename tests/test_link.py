import json
import re
from base64 import urlsafe_b64decode
from datetime import date

import pytest
from httpx import AsyncClient

from config import settings
from regels.bericht import link_voor
from regels.diensten import DIENSTEN
from tests.conftest import voeg_vrijwilliger_toe

ADRES = "https://voorbeeld.nl/mijn-diensten/"


def inhoud_van(link: str) -> dict:
    code = link.partition("#")[2]
    return json.loads(urlsafe_b64decode(code + "=" * (-len(code) % 4)))


async def zet_op(client: AsyncClient, vrijwilliger: dict, dienst: str) -> None:
    response = await client.post(f"/api/diensten/{dienst}/inroosteringen", json={"vrijwilliger_id": vrijwilliger["id"]})
    assert response.status_code == 201


def test_link_bevat_alleen_voornaam_datum_en_diensten_op_volgorde():
    diensten = [dienst for dienst in DIENSTEN if dienst.naam in ("Opbouw donderdag", "Afbouw zondag")]

    link = link_voor("Zoë Kuipers", diensten[::-1], ADRES, date(2027, 6, 1))

    assert re.fullmatch(re.escape(ADRES) + r"#[\w-]+", link, re.ASCII)
    assert inhoud_van(link) == {
        "naam": "Zoë",
        "gemaakt": "2027-06-01",
        "diensten": [
            ["2027-06-17", "09:00 - 17:00", "Opbouw donderdag"],
            ["2027-06-20", "16:00 - 22:00", "Afbouw zondag"],
        ],
    }


@pytest.mark.anyio
async def test_genereer_link_geeft_alleen_de_eigen_diensten(client: AsyncClient):
    daan = await voeg_vrijwilliger_toe(client, naam="Daan Kuipers")
    sanne = await voeg_vrijwilliger_toe(client, naam="Sanne de Boer")
    await zet_op(client, daan, "opbouw-donderdag")
    await zet_op(client, sanne, "kassa-vrijdag")

    pagina = await client.get(f"/vrijwilligers/{daan['id']}")
    gevonden = re.search(re.escape(settings.link_adres) + r"#[\w-]+", pagina.text)

    assert "Genereer link" in pagina.text
    assert gevonden
    assert [dienst for _, _, dienst in inhoud_van(gevonden[0])["diensten"]] == ["Opbouw donderdag"]


@pytest.mark.anyio
async def test_genereer_link_staat_er_alleen_met_een_dienst(client: AsyncClient):
    daan = await voeg_vrijwilliger_toe(client, naam="Daan")

    assert "Genereer link" not in (await client.get(f"/vrijwilligers/{daan['id']}")).text


@pytest.mark.anyio
@pytest.mark.parametrize(("adres", "waarschuwt"), [("http://127.0.0.1:8000/mijn-diensten/", True), (ADRES, False)])
async def test_app_zegt_het_als_de_link_alleen_op_deze_computer_werkt(
    client: AsyncClient, monkeypatch, adres: str, waarschuwt: bool
):
    monkeypatch.setattr(settings, "link_adres", adres)
    daan = await voeg_vrijwilliger_toe(client, naam="Daan")
    await zet_op(client, daan, "opbouw-donderdag")

    pagina = await client.get(f"/vrijwilligers/{daan['id']}")

    assert ("werkt alleen nog op deze computer" in pagina.text) == waarschuwt


@pytest.mark.anyio
async def test_pagina_voor_de_vrijwilliger_heeft_geen_weg_naar_het_beheer(client: AsyncClient):
    pagina = await client.get("/mijn-diensten/")

    assert pagina.status_code == 200
    assert "href=" not in pagina.text
    assert "<form" not in pagina.text
