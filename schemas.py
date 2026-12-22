import re
from collections.abc import Sequence
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class VrijwilligerBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    naam: str = Field(min_length=1, max_length=100)
    email: EmailStr = Field(max_length=120)
    team: str = Field(min_length=1, max_length=20)
    geboortedatum: date | None = None
    ehbo: Literal["ja", "nee", "onbekend"] = "onbekend"

    @field_validator("team")
    @classmethod
    def team_in_kleine_letters(cls, team: str) -> str:
        return team.lower()

    @field_validator("geboortedatum")
    @classmethod
    def geboortedatum_niet_in_de_toekomst(cls, geboortedatum: date | None) -> date | None:
        if geboortedatum and geboortedatum > date.today():
            raise ValueError("Deze datum ligt in de toekomst.")
        return geboortedatum


class VrijwilligerCreate(VrijwilligerBase):
    @field_validator("geboortedatum")
    @classmethod
    def geboortejaar_is_volledig(cls, geboortedatum: date | None) -> date | None:
        if geboortedatum and geboortedatum.year < 1900:
            raise ValueError("Klopt het jaar? Vul vier cijfers in, zoals 1998.")
        return geboortedatum


class VrijwilligerUpdate(VrijwilligerCreate):
    pass


class VrijwilligerResponse(VrijwilligerBase):
    model_config = ConfigDict(from_attributes=True)

    id: int


class Plaktekst(BaseModel):
    tekst: str = Field(min_length=1, max_length=100_000)


class PlakRij(BaseModel):
    naam: str
    email: str
    fouten: list[str]


class PlakControle(BaseModel):
    rijen: list[PlakRij]
    aantal_goed: int


class TeamBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    naam: str = Field(min_length=1, max_length=20)

    @field_validator("naam")
    @classmethod
    def naam_in_kleine_letters(cls, naam: str) -> str:
        if not re.fullmatch(r"[\w -]+", naam):
            raise ValueError("Gebruik alleen letters, cijfers, spaties en streepjes.")
        return naam.lower()


class TeamCreate(TeamBase):
    pass


class TeamResponse(TeamBase):
    model_config = ConfigDict(from_attributes=True)

    id: int


class DienstResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    naam: str
    begin: datetime
    einde: datetime
    wanneer: str
    aantal_nodig: int
    minimale_leeftijd: int
    ehbo_nodig: bool


class DienstBeoordeling(BaseModel):
    dienst_id: str
    dienst: str
    uitkomst: str
    reden: str


class InroosteringCreate(BaseModel):
    vrijwilliger_id: int


class InroosteringResponse(BaseModel):
    dienst_id: str
    dienst: str
    vrijwilliger_id: int
    vrijwilliger: str


class Indeling(BaseModel):
    vrijwilliger: VrijwilligerResponse
    uitkomst: str
    reden: str


MELDINGEN = {
    "missing": "Dit veld is verplicht.",
    "string_too_long": "Gebruik hooguit {max_length} tekens.",
    "literal_error": "Kies een van de mogelijkheden.",
    "int_parsing": "Vul een heel getal in.",
    "int_type": "Vul een heel getal in.",
    "int_from_float": "Vul een heel getal in, zonder komma.",
    "date_type": "Vul een geldige datum in.",
    "date_parsing": "Vul een geldige datum in.",
    "date_from_datetime_parsing": "Vul een geldige datum in.",
    "date_from_datetime_inexact": "Vul een geldige datum in.",
    "bool_parsing": "Kies ja of nee.",
    "bool_type": "Kies ja of nee.",
    "greater_than_equal": "Dit moet minstens {ge} zijn.",
    "greater_than": "Dit moet meer dan {gt} zijn.",
    "less_than_equal": "Dit mag hooguit {le} zijn.",
    "less_than": "Dit moet minder dan {lt} zijn.",
    "json_invalid": "De gegevens konden niet worden gelezen.",
}


def nederlandse_melding(fout: dict) -> str:
    ctx = fout.get("ctx", {})
    if fout["type"] == "string_too_short":
        return "Vul dit veld in." if ctx["min_length"] == 1 else f"Gebruik minstens {ctx['min_length']} tekens."
    if fout["type"] == "value_error":
        if "email address" in fout["msg"]:
            return "Dit is geen geldig e-mailadres."
        return fout["msg"].removeprefix("Value error, ")
    if fout["type"] in MELDINGEN:
        return MELDINGEN[fout["type"]].format(**ctx)
    return fout["msg"]


VELDNAMEN = {
    "naam": "Naam",
    "email": "E-mailadres",
    "team": "Team",
    "geboortedatum": "Geboortedatum",
    "ehbo": "EHBO-diploma",
}


def nederlandse_foutregels(fouten: Sequence) -> list[str]:
    return [
        f"{VELDNAMEN[fout['loc'][0]]}: {nederlandse_melding(fout) if fout['input'] else 'Vul dit veld in.'}"
        for fout in fouten
    ]


def nederlandse_foutmeldingen(fouten: Sequence[dict]) -> list[dict]:
    return [fout | {"msg": nederlandse_melding(fout)} for fout in fouten]
