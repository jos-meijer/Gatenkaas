from datetime import date

from sqlalchemy import Date, ForeignKey, Integer, String, UniqueConstraint, event
from sqlalchemy.orm import Mapped, mapped_column

from database import Base

STANDAARDTEAMS = ["bar", "kassa", "opbouw", "informatie"]


class Team(Base):
    __tablename__ = "teams"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    naam: Mapped[str] = mapped_column(String(20), nullable=False, unique=True)


@event.listens_for(Team.__table__, "after_create")
def standaardteams_toevoegen(tabel, verbinding, **_):
    verbinding.execute(tabel.insert(), [{"naam": naam} for naam in STANDAARDTEAMS])


class Vrijwilliger(Base):
    __tablename__ = "vrijwilligers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    naam: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(120), nullable=False)
    team: Mapped[str] = mapped_column(String(20), ForeignKey("teams.naam"), nullable=False, index=True)
    geboortedatum: Mapped[date | None] = mapped_column(Date, nullable=True)
    ehbo: Mapped[str] = mapped_column(String(10), nullable=False, default="onbekend", server_default="onbekend")


class Inroostering(Base):
    __tablename__ = "inroosteringen"
    __table_args__ = (UniqueConstraint("dienst_id", "vrijwilliger_id", name="uq_inroosteringen_dienst_vrijwilliger"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    dienst_id: Mapped[str] = mapped_column(String(50), nullable=False)
    vrijwilliger_id: Mapped[int] = mapped_column(Integer, ForeignKey("vrijwilligers.id"), nullable=False, index=True)
