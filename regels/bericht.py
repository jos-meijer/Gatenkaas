from collections.abc import Sequence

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
