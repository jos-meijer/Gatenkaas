from alembic.config import Config

from alembic import command
from config import settings


def test_migraties_sluiten_aan_op_de_modellen(tmp_path, monkeypatch):
    database = tmp_path / "migraties.db"
    monkeypatch.setattr(settings, "database_url", f"sqlite+aiosqlite:///{database}")
    alembic_config = Config("alembic.ini")

    command.upgrade(alembic_config, "head")
    command.check(alembic_config)

    assert database.exists()
