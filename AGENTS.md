# AGENTS.md

Deze afspraken gelden voor het hele project. De AGENTS.md in een submap vult deze afspraken aan.

## Project

Gatenkaas, een prototype in FastAPI met async SQLAlchemy, Pydantic, Alembic en SQLite. De pagina's zijn Jinja-templates met Bootstrap, en Turbo wisselt van pagina zonder opnieuw te laden. Nieuwe gegevens gaan via JavaScript naar de API. Waar het over gaat staat in `README.md`, het plan en de stand van zaken in `plan.md`. Alle data is nepdata.

## Opbouw

Elke map heeft een eigen `AGENTS.md` met de afspraken die alleen daar gelden.

- `main.py`: de app, de HTML-pagina's en de foutpagina's. De pagina's halen hun data op met de functies uit `routers/`, net als de API
- `config.py`: instellingen uit `.env`
- `database.py`: de verbinding met de database
- `models.py`: de tabellen. Pas je die aan, volg dan ook `alembic/AGENTS.md`
- `schemas.py`: wat de API in- en uitgaat, met de controles op invoer en de foutmeldingen in het Nederlands
- `populate_db.py`: zet de nepdata klaar, en laat staan wat iemand zelf heeft toegevoegd
- `routers/`: de API onder `/api`
- `inroosteren.py`: verandert als enige wie er op een dienst staat, en bewaakt daarbij de regels
- `regels/`: de diensten en de regels voor het indelen
- `templates/` en `static/`: de pagina's en het JavaScript
- `alembic/`: de migraties van de database
- `tests/`: de tests
- `docs/`: de installatie en hulp bij problemen in `installeren.md`, de opdrachten voor studenten in `opdrachten.md`, de stappen van een eigen idee naar een app in `zelf-bouwen.md`, de eisen in `eisen.md`, de begrippen in `domeinmodel.md`, de ontwerpkeuzes in `ontwerp.md`, de schermafbeelding in de README, en in `mijn-diensten/` de pagina die een vrijwilliger met een link opent. De hele map staat online met GitHub Pages

## Eerst de eis

Verandert een vraag wat de app doet, begin dan niet met bouwen.

1. Lees `docs/eisen.md`. Kijk of er al een eis is, en of er een besluit tegen is.
2. Is de wens vaag, stel dan eerst vragen. Vul niets zelf in.
3. Leg een eis voor met een reden en een acceptatiecriterium, in dezelfde vorm als de andere eisen.
4. Bouw pas na akkoord. Zet de eis dan in `docs/eisen.md`, en schrijf er minstens één test bij.

Voor een fout, een tekst of iets kleins aan het uiterlijk is geen eis nodig.

## Stijl

Deze afspraken gelden voor alle code.

- Schrijf nieuwe code in dezelfde stijl als de bestaande code.
- Gebruik Nederlandse namen, zoals vrijwilliger en dienst.
- Gebruik `async` en `await` voor alles wat met de database praat.
- Voeg geen bibliotheken toe zonder het eerst te vragen.
- Schrijf geen comments die herhalen wat de code al zegt.

## Documenten

De README is voor mensen, `AGENTS.md` is voor de agent.

- Houd de README kort: wat de app doet, hoe je hem probeert en waarom hij zo gemaakt is. Meer uitleg staat in `docs/`.
- Afspraken voor de agent en uitleg over mappen en bestanden staan in `AGENTS.md`, en niet in de README.

## Starten

Met deze commando's zet je het project klaar.

- Installeren: `uv sync`, en de eerste keer `cp .env.example .env`
- Database aanmaken of bijwerken: `uv run alembic upgrade head`
- Nepdata laden: `uv run python populate_db.py`
- De app draait bij de student in een eigen terminal met `uv run fastapi dev main.py`, op http://127.0.0.1:8000. De app laadt zichzelf opnieuw na elke wijziging. Het starten laat je aan de student, want een server die jij start, blokkeert je terminal.

## Na elke wijziging

De student bekijkt na elke prompt meteen in de browser wat er veranderd is. Rond daarom elke wijziging zo af:

1. Draai na elkaar `uv run ruff format`, `uv run ruff check --fix`, `uv run ty check` en `uv run pytest -q`, tot alles groen is. Een melding of een rode test los je op in de code. Deze controles zijn voor jou, en de student hoeft de uitvoer niet te zien.
2. Controleer dat http://127.0.0.1:8000/health `{"status":"ok"}` geeft. Krijg je geen antwoord, vraag de student dan om de app te starten.
3. Open elke pagina die je hebt veranderd op http://127.0.0.1:8000 en controleer dat hij laadt, zonder foutpagina.
4. Sluit af met wat er veranderd is, of de tests groen zijn, en een link naar de pagina waar de student het kan zien.

Je bent klaar als de controles en tests groen zijn, de app gezond is en de student een link heeft om op te klikken.

## Git

Voor Git gelden twee afspraken.

- Commit alleen als ik erom vraag.
- Push nooit naar main.
