# Routers

Hier staat de API. Elke router hoort bij één onderdeel en wordt in `main.py` onder `/api` gekoppeld.

- Elke route heeft een `response_model` uit `schemas.py`.
- Controleer invoer in `schemas.py` met Pydantic. Alleen wat de database moet weten, zoals of een team bestaat, controleer je in de route, met `veldfout` uit `fouten.py`.
- Gebruik `DbSession` uit `database.py` voor de database, en geef een 404 met een Nederlandse melding als iets niet bestaat.
- Haal data op met `alle_vrijwilligers`, `vrijwilliger_of_404`, `alle_teams`, `team_of_404`, `dienst_of_404` en `huidig_rooster`. Nieuwe ophaalfuncties komen ook hier, en `main.py` gebruikt deze functies.
