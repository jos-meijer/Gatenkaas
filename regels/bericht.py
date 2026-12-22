import json
from base64 import urlsafe_b64encode
from collections.abc import Sequence
from datetime import date

from regels.diensten import Dienst


def bericht_voor(naam: str, diensten: Sequence[Dienst]) -> str:
    """Het eigen rooster als gewone tekst, om in een groepsapp of mail te plakken."""
    regels = [f"Hoi {naam.split()[0]}, dit zijn je diensten:"]
    dag = None
    for dienst in sorted(diensten, key=lambda dienst: dienst.begin):
        if dienst.dag_en_datum != dag:
            dag = dienst.dag_en_datum
            regels += ["", dag.capitalize()]
        regels.append(f"{dienst.tijd}, {dienst.naam}")
    return "\n".join(regels)


def link_voor(naam: str, diensten: Sequence[Dienst], adres: str, vandaag: date) -> str:
    """Een link met het eigen rooster erin. Wat achter het hekje staat, stuurt een browser nooit naar de server."""
    rooster = {
        "naam": naam.split()[0],
        "gemaakt": vandaag.isoformat(),
        "diensten": [
            [dienst.datum.isoformat(), dienst.tijd, dienst.naam]
            for dienst in sorted(diensten, key=lambda dienst: dienst.begin)
        ],
    }
    tekst = json.dumps(rooster, ensure_ascii=False, separators=(",", ":"))
    return f"{adres}#{urlsafe_b64encode(tekst.encode()).decode().rstrip('=')}"
