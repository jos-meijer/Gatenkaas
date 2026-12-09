# Alembic

Hier staan de migraties. Elke wijziging aan een tabel is een nieuw bestand in `versions/`.

- Heb je een tabel in `models.py` veranderd, maak dan een migratie met `uv run alembic revision --autogenerate -m "korte omschrijving"` en draai daarna `uv run alembic upgrade head`.
- Controleer met `uv run alembic check` dat de migraties bij `models.py` passen.
- Lees een nieuwe migratie na voordat je hem draait.
- Pas een bestaande migratie nooit aan, en wis de database niet om een wijziging erdoor te krijgen.
