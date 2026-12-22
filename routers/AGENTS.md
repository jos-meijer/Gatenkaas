# Routers

Hier staat de API. Elke router hoort bij één onderdeel en wordt in `main.py` onder `/api` gekoppeld.

- Elke route heeft een `response_model` uit `schemas.py`.
- Controleer invoer in `schemas.py` met Pydantic. Alleen wat de database moet weten, zoals of een team bestaat, controleer je in de route, met `veldfout` uit `fouten.py`.
- Gebruik `DbSession` uit `database.py` voor de database, en geef een 404 met een Nederlandse melding als iets niet bestaat.
- Verander nooit zelf een `Inroostering` in een route. Inroosteren, van een dienst halen, en een vrijwilliger wijzigen of verwijderen gaan via `inroosteren.py`. Een nieuwe handeling zet je daar ook neer, binnen `async with slot`.
- `inroosteren.py` kent geen FastAPI. Gaat iets niet door, dan geeft het `NietGevonden`, `KanNiet` of `BevestigingNodig`, en `main.py` maakt daar een 404 of 409 van.
- Haal data op met `alle_vrijwilligers`, `vrijwilliger_of_404`, `alle_teams`, `team_of_404`, `dienst_of_404` en `huidig_rooster`. In het rooster zitten alle vrijwilligers al, dus haal die er niet apart bij op. Nieuwe ophaalfuncties komen ook hier, en `main.py` gebruikt deze functies.
