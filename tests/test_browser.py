"""Deze tests klikken in een echte browser. Zonder die browser of zonder internet worden ze overgeslagen."""

import asyncio
import os
from collections.abc import AsyncGenerator

import pytest
import uvicorn
from httpx import AsyncClient
from playwright.async_api import Error, Page, async_playwright, expect
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

import inroosteren
from database import Base, get_db
from main import app
from tests.conftest import voeg_vrijwilliger_toe

BAR = '.rooster [data-dienst="bar-zondag"]'


def sla_over(reden: str) -> None:
    # Op GitHub moeten deze tests altijd draaien.
    if os.environ.get("CI"):
        pytest.fail(reden)
    pytest.skip(reden)


@pytest.fixture
async def adres(tmp_path, monkeypatch) -> AsyncGenerator[str]:
    """De app op een vrije poort, met een eigen testdatabase."""
    engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path / 'test.db'}")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    sessie = async_sessionmaker(engine, expire_on_commit=False)

    async def eigen_verbinding():
        async with sessie() as db:
            yield db

    monkeypatch.setattr(inroosteren, "slot", asyncio.Lock())
    monkeypatch.setitem(app.dependency_overrides, get_db, eigen_verbinding)
    server = uvicorn.Server(uvicorn.Config(app, port=0, log_level="warning"))
    taak = asyncio.create_task(server.serve())
    async with asyncio.timeout(10):
        while not server.started:
            await asyncio.sleep(0.01)
    yield f"http://127.0.0.1:{server.servers[0].sockets[0].getsockname()[1]}"
    server.should_exit = True
    await taak
    await engine.dispose()


@pytest.fixture
async def client(adres: str) -> AsyncGenerator[AsyncClient]:
    async with AsyncClient(base_url=adres) as ac:
        yield ac


@pytest.fixture
async def pagina(adres: str) -> AsyncGenerator[Page]:
    async with async_playwright() as playwright:
        try:
            browser = await playwright.chromium.launch()
        except Error as fout:
            if "Executable doesn't exist" not in str(fout):
                raise
            sla_over("Er is geen testbrowser. Draai: uv run playwright install --only-shell chromium")
            raise
        pagina = await browser.new_page(
            base_url=adres, viewport={"width": 1536, "height": 800}, reduced_motion="reduce", locale="nl-NL"
        )
        fouten: list[str] = []
        pagina.on("pageerror", lambda fout: fouten.append(str(fout)))
        yield pagina
        await browser.close()
        assert fouten == []


async def open_rooster(pagina: Page) -> None:
    await pagina.goto("/rooster")
    if not await pagina.evaluate("Boolean(window.bootstrap && window.Turbo)"):
        sla_over("Bootstrap en Turbo komen van internet, en konden niet worden geladen.")


async def zet_op_bar(client: AsyncClient, vrijwilliger: dict) -> None:
    response = await client.post(
        "/api/diensten/bar-zondag/inroosteringen", json={"vrijwilliger_id": vrijwilliger["id"]}
    )
    assert response.status_code == 201


@pytest.mark.anyio
async def test_kiezen_en_op_een_vrije_plek_klikken_roostert_in(client: AsyncClient, pagina: Page):
    await voeg_vrijwilliger_toe(client, naam="Sanne")
    await open_rooster(pagina)

    await pagina.locator('[data-mens][data-naam="Sanne"]').click()
    await pagina.locator(BAR).get_by_text("Zet Sanne hier").first.click()

    await expect(pagina.locator(f"{BAR} .dienst-naam")).to_have_text(["Sanne"])


@pytest.mark.anyio
async def test_slepen_naar_een_dienst_roostert_in(client: AsyncClient, pagina: Page):
    await voeg_vrijwilliger_toe(client, naam="Sanne")
    await open_rooster(pagina)

    await pagina.locator('[data-mens][data-naam="Sanne"]').drag_to(pagina.locator(BAR))

    await expect(pagina.locator(f"{BAR} .dienst-naam")).to_have_text(["Sanne"])


@pytest.mark.anyio
async def test_ongedaan_maken_zet_iemand_terug_op_de_dienst(client: AsyncClient, pagina: Page):
    await zet_op_bar(client, await voeg_vrijwilliger_toe(client, naam="Sanne"))
    await open_rooster(pagina)

    await pagina.get_by_role("button", name="Haal Sanne van Bar zondag").click()
    await expect(pagina.locator(f"{BAR} .dienst-naam")).to_have_count(0)
    await pagina.get_by_role("button", name="Ongedaan maken").click()

    await expect(pagina.locator(f"{BAR} .dienst-naam")).to_have_text(["Sanne"])


@pytest.mark.anyio
async def test_venster_gaat_van_dienst_naar_vrijwilliger_en_terug(client: AsyncClient, pagina: Page):
    await voeg_vrijwilliger_toe(client, naam="Sanne")
    await open_rooster(pagina)
    venster = pagina.locator("#venster")

    await pagina.locator(BAR).get_by_role("link", name="Bar zondag", exact=True).click()
    await expect(venster.locator("h1")).to_have_text("Bar zondag")
    await venster.get_by_role("link", name="Sanne", exact=True).click()
    await expect(venster.locator("h1")).to_have_text("Sanne")
    await venster.get_by_role("button", name="Terug naar Bar zondag").click()

    await expect(venster.locator("h1")).to_have_text("Bar zondag")


@pytest.mark.anyio
async def test_wie_te_jong_blijkt_gaat_pas_na_toch_opslaan_van_de_dienst(client: AsyncClient, pagina: Page):
    await zet_op_bar(client, await voeg_vrijwilliger_toe(client, naam="Sanne"))
    await open_rooster(pagina)
    venster = pagina.locator("#venster")

    await pagina.locator(BAR).get_by_role("link", name="Sanne", exact=True).click()
    await venster.get_by_label("Geboortedatum").fill("2010-01-01")
    await venster.get_by_role("button", name="Opslaan", exact=True).click()
    await expect(venster.get_by_role("alert")).to_contain_text("Sanne gaat van de dienst af")
    await expect(pagina.locator(f"{BAR} .dienst-naam")).to_have_text(["Sanne"])
    await venster.get_by_role("button", name="Toch opslaan").click()

    await expect(pagina.locator(f"{BAR} .dienst-naam")).to_have_count(0)


@pytest.mark.anyio
async def test_voorstel_staat_pas_na_overnemen_op_het_rooster(client: AsyncClient, pagina: Page):
    await voeg_vrijwilliger_toe(client, naam="Sanne")
    await open_rooster(pagina)
    namen = pagina.locator(".rooster .dienst-naam")

    await pagina.get_by_role("button", name="Vul automatisch").click()
    voorgesteld = pagina.locator(".rooster .voorgesteld")
    await expect(voorgesteld.first).to_contain_text("Sanne")
    aantal = await voorgesteld.count()
    await expect(namen).to_have_count(0)
    await pagina.get_by_role("button", name="Overnemen").click()

    await expect(namen).to_have_count(aantal)
