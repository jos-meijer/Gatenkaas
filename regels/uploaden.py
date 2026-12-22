import csv
import io
import re
from datetime import datetime

from openpyxl import load_workbook

KOLOMMEN = ["naam", "email", "team", "geboortedatum", "ehbo"]
VERPLICHT = ["naam", "email", "team"]
KOPNAMEN = {
    "naam": "naam",
    "volledigenaam": "naam",
    "email": "email",
    "emailadres": "email",
    "mail": "email",
    "mailadres": "email",
    "team": "team",
    "geboortedatum": "geboortedatum",
    "geboren": "geboortedatum",
    "ehbo": "ehbo",
    "ehbodiploma": "ehbo",
}
MAX_RIJEN = 2000
DATUMVORMEN = ["%d-%m-%Y", "%d/%m/%Y", "%d.%m.%Y", "%Y-%m-%d"]


def lees_bestand(bestandsnaam: str, inhoud: bytes) -> list[dict[str, str | None]]:
    """Leest een Excel- of csv-bestand. Een rij met kolomnamen mag, en bepaalt dan de volgorde."""
    naam = bestandsnaam.lower()
    if naam.endswith(".xlsx"):
        rijen = rijen_uit_excel(inhoud)
    elif naam.endswith(".csv"):
        rijen = rijen_uit_csv(inhoud)
    else:
        raise ValueError("Kies een Excel-bestand (.xlsx) of een csv-bestand (.csv).")
    rijen = [rij for rij in rijen if any(rij)]
    if not rijen:
        raise ValueError("Dit bestand is leeg.")
    if len(rijen) > MAX_RIJEN:
        raise ValueError(f"Dit bestand heeft te veel rijen. Er kunnen er hooguit {MAX_RIJEN} tegelijk.")
    return vrijwilligers_uit(rijen)


def rijen_uit_excel(inhoud: bytes) -> list[list[str]]:
    try:
        werkmap = load_workbook(io.BytesIO(inhoud), read_only=True, data_only=True)
        return [[celtekst(cel) for cel in rij] for rij in werkmap.worksheets[0].iter_rows(values_only=True)]
    except Exception as fout:
        # Een kapot bestand of een bestand met een wachtwoord geeft in openpyxl veel verschillende fouten.
        raise ValueError(
            "Dit Excel-bestand kan niet worden gelezen. Haal een wachtwoord eraf, of bewaar het opnieuw als .xlsx."
        ) from fout


def celtekst(waarde: object) -> str:
    if waarde is None:
        return ""
    if isinstance(waarde, bool):
        return "ja" if waarde else "nee"
    if isinstance(waarde, datetime):
        return waarde.date().isoformat()
    return str(waarde).strip()


def rijen_uit_csv(inhoud: bytes) -> list[list[str]]:
    try:
        tekst = csvtekst(inhoud)
        eerste_regel = tekst.strip().split("\n")[0]
        scheiding = max(";\t,", key=eerste_regel.count)
        lezer = csv.reader(io.StringIO(tekst, newline=""), delimiter=scheiding)
        return [[cel.strip() for cel in rij] for rij in lezer]
    except (UnicodeDecodeError, csv.Error) as fout:
        raise ValueError("Dit csv-bestand kan niet worden gelezen. Bewaar het in Excel opnieuw als csv.") from fout


def csvtekst(inhoud: bytes) -> str:
    try:
        return inhoud.decode("utf-8-sig")
    except UnicodeDecodeError:
        # Excel op Windows bewaart een gewone csv niet als UTF-8. Zonder deze stap gaan namen met accenten stuk.
        return inhoud.decode("cp1252")


def vrijwilligers_uit(rijen: list[list[str]]) -> list[dict[str, str | None]]:
    kolommen: list[str | None] = list(KOLOMMEN)
    kop = [KOPNAMEN.get(re.sub(r"[^a-z]", "", cel.lower())) for cel in rijen[0]]
    if len([naam for naam in kop if naam]) >= 2:
        ontbreekt = [naam for naam in VERPLICHT if naam not in kop]
        if ontbreekt:
            raise ValueError(f"Deze kolom ontbreekt: {', '.join(ontbreekt).replace('email', 'e-mailadres')}.")
        kolommen = kop
        rijen = rijen[1:]
    return [gegevens_uit(dict(zip(kolommen, rij, strict=False))) for rij in rijen]


def gegevens_uit(cellen: dict[str | None, str]) -> dict[str, str | None]:
    return {
        "naam": cellen.get("naam", ""),
        "email": cellen.get("email", ""),
        "team": cellen.get("team", ""),
        "geboortedatum": lees_datum(cellen.get("geboortedatum", "")),
        "ehbo": cellen.get("ehbo", "").lower() or "onbekend",
    }


def lees_datum(tekst: str) -> str | None:
    for vorm in DATUMVORMEN:
        try:
            return datetime.strptime(tekst, vorm).date().isoformat()
        except ValueError:
            continue
    return tekst or None
