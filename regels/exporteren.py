from __future__ import annotations

import csv
import io
from collections.abc import Mapping
from typing import TYPE_CHECKING

from regels.diensten import DIENSTEN
from regels.indeling import Rooster

if TYPE_CHECKING:
    from models import Vrijwilliger

KOLOMMEN = ["Datum", "Begin", "Einde", "Dienst", "Naam", "Team"]


def rooster_als_csv(rooster: Rooster, vrijwilligers: Mapping[int, Vrijwilliger]) -> bytes:
    """Het rooster met één rij per plek. De puntkomma's en de BOM zijn nodig om het direct in Excel te openen."""
    tekst = io.StringIO(newline="")
    schrijver = csv.writer(tekst, delimiter=";")
    schrijver.writerow(KOLOMMEN)
    for dienst in sorted(DIENSTEN, key=lambda dienst: dienst.begin):
        wanneer = [f"{dienst.begin:%d-%m-%Y}", f"{dienst.begin:%H:%M}", f"{dienst.einde:%H:%M}", dienst.naam]
        for vrijwilliger_id in rooster.ingeroosterd(dienst):
            vrijwilliger = vrijwilligers[vrijwilliger_id]
            schrijver.writerow([*wanneer, veilig(vrijwilliger.naam), veilig(vrijwilliger.team.capitalize())])
        for _ in range(rooster.vrij(dienst)):
            schrijver.writerow([*wanneer, "Nog vrij", ""])
    return tekst.getvalue().encode("utf-8-sig")


def veilig(tekst: str) -> str:
    # Excel ziet een cel die zo begint als formule, en voert die uit bij het openen.
    return f"'{tekst}" if tekst.startswith(("=", "+", "-", "@")) else tekst
