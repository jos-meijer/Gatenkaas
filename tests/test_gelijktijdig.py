import asyncio
from collections.abc import AsyncGenerator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

import inroosteren
from database import Base, get_db
from main import app
from tests.conftest import geboren_bij_leeftijd, voeg_vrijwilliger_toe


@pytest.fixture
async def client(tmp_path, monkeypatch) -> AsyncGenerator[AsyncClient]:
    """Elk verzoek heeft hier een eigen verbinding, net als in de echte app."""
    engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path / 'test.db'}")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    sessie = async_sessionmaker(engine, expire_on_commit=False)

    async def eigen_verbinding():
        async with sessie() as db:
            yield db

    # Een slot hoort bij één event loop, en elke test heeft een eigen.
    monkeypatch.setattr(inroosteren, "slot", asyncio.Lock())
    monkeypatch.setitem(app.dependency_overrides, get_db, eigen_verbinding)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac
    await engine.dispose()


async def rooster_tegelijk_in(client: AsyncClient, dienst_id: str, vrijwilligers: list[dict]) -> list[int]:
    url = f"/api/diensten/{dienst_id}/inroosteringen"
    responses = await asyncio.gather(
        *(client.post(url, json={"vrijwilliger_id": vrijwilliger["id"]}) for vrijwilliger in vrijwilligers)
    )
    return sorted(response.status_code for response in responses)


@pytest.mark.anyio
async def test_zes_mensen_tegelijk_op_een_plek_geeft_een_inroostering(client: AsyncClient):
    zes = [await voeg_vrijwilliger_toe(client, naam=f"Mens {nummer}") for nummer in range(6)]

    assert await rooster_tegelijk_in(client, "informatie-zaterdag", zes) == [201, 409, 409, 409, 409, 409]


@pytest.mark.anyio
async def test_dubbelklik_roostert_iemand_een_keer_in(client: AsyncClient):
    sanne = await voeg_vrijwilliger_toe(client)

    assert await rooster_tegelijk_in(client, "bar-zondag", [sanne, sanne]) == [201, 409]


@pytest.mark.anyio
async def test_wie_tegelijk_minderjarig_blijkt_staat_niet_achter_de_bar(client: AsyncClient):
    sanne = await voeg_vrijwilliger_toe(client)
    zeventien = sanne | {"geboortedatum": geboren_bij_leeftijd(17).isoformat()}

    await asyncio.gather(
        rooster_tegelijk_in(client, "bar-zondag", [sanne]),
        client.put(f"/api/vrijwilligers/{sanne['id']}", params={"bevestigd": True}, json=zeventien),
    )

    beoordelingen = (await client.get(f"/api/vrijwilligers/{sanne['id']}/diensten")).json()
    assert {dienst["dienst_id"]: dienst["uitkomst"] for dienst in beoordelingen}["bar-zondag"] == "Kan niet"
