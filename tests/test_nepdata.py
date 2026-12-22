from models import Vrijwilliger
from populate_db import NEPDATA, ROOSTER
from regels.diensten import dienst_met_id
from regels.indeling import KAN_INGEDEELD_WORDEN, Rooster


def test_het_rooster_in_de_nepdata_voldoet_aan_de_regels():
    vrijwilligers = {str(gegevens["email"]).split("@")[0]: Vrijwilliger(**gegevens) for gegevens in NEPDATA}
    for nummer, vrijwilliger in enumerate(vrijwilligers.values(), start=1):
        vrijwilliger.id = nummer

    rooster = Rooster()
    for dienst_id, voornamen in ROOSTER.items():
        dienst = dienst_met_id(dienst_id)
        assert dienst, dienst_id
        for voornaam in voornamen:
            uitkomst, reden = rooster.beoordeel(vrijwilligers[voornaam], dienst)
            assert uitkomst == KAN_INGEDEELD_WORDEN, f"{voornaam} op {dienst.naam}: {reden}"
            rooster.plekken.setdefault(dienst.id, []).append(vrijwilligers[voornaam].id)
