from collections.abc import AsyncGenerator
from datetime import date

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from database import Base, get_db
from main import app


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
async def db_session() -> AsyncGenerator[AsyncSession]:
    engine = create_async_engine("sqlite+aiosqlite://", poolclass=StaticPool)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    test_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with test_session() as session:
        yield session

    await engine.dispose()


@pytest.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient]:
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()


def geboren_bij_leeftijd(leeftijd: int) -> date:
    """Een geboortedatum waarmee iemand tijdens het hele festival deze leeftijd heeft."""
    return date(2027 - leeftijd, 1, 1)


async def voeg_vrijwilliger_toe(client: AsyncClient, leeftijd: int = 22, **gegevens) -> dict:
    geboortedatum = geboren_bij_leeftijd(leeftijd).isoformat()
    standaard = {"naam": "Sanne", "email": "sanne@voorbeeld.nl", "team": "bar", "geboortedatum": geboortedatum}
    response = await client.post("/api/vrijwilligers", json=standaard | gegevens)
    assert response.status_code == 201, response.text
    return response.json()
