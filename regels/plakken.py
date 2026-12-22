import csv
import re
from datetime import datetime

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
DATUMVORMEN = ["%d-%m-%Y", "%d/%m/%Y", "%d.%m.%Y", "%Y-%m-%d"]


def lees_plaktekst(tekst: str) -> list[dict[str, str | None]]:
    """Leest cellen uit Excel of een csv-bestand. Een rij met kolomnamen mag, en bepaalt dan de volgorde."""
    scheiding = "\t" if "\t" in tekst else ";"
    rijen = [[cel.strip() for cel in rij] for rij in csv.reader(tekst.splitlines(), delimiter=scheiding)]
    rijen = [rij for rij in rijen if any(rij)]
    if not rijen:
        return []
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
