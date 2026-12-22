import pytest
from httpx import AsyncClient

from regels.bericht import bericht_voor
from regels.diensten import DIENSTEN
from tests.conftest import voeg_vrijwilliger_toe


def test_bericht_noemt_dagen_tijden_en_diensten_op_volgorde():
    diensten = [dienst for dienst in DIENSTEN if dienst.naam in ("Opbouw donderdag", "Afbouw zondag")]

    assert bericht_voor("Daan Kuipers", diensten[::-1]) == (
        "Hoi Daan, dit zijn je diensten:\n"
        "\n"
        "Donderdag 17 juni\n"
        "09:00 - 17:00, Opbouw donderdag\n"
        "\n"
        "Zondag 20 juni\n"
        "16:00 - 22:00, Afbouw zondag"
    )


@pytest.mark.anyio
async def test_kopieerknop_staat_er_alleen_met_een_dienst(client: AsyncClient):
    daan = await voeg_vrijwilliger_toe(client, naam="Daan")
    zonder = await client.get(f"/vrijwilligers/{daan['id']}")
    await client.post("/api/diensten/opbouw-donderdag/inroosteringen", json={"vrijwilliger_id": daan["id"]})
    met = await client.get(f"/vrijwilligers/{daan['id']}")

    assert "Kopieer rooster" not in zonder.text
    assert "Hoi Daan, dit zijn je diensten" in met.text
