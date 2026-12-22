from datetime import date, datetime

from models import Vrijwilliger
from regels.diensten import Dienst, dienst_met_id, overlapt
from regels.indeling import Rooster, aantal_dat_kan, beoordeel, leeftijd_op, telling
from tests.conftest import geboren_bij_leeftijd

BARDIENST = Dienst("Bar vrijdagavond", 18, False, 3, datetime(2027, 6, 18, 20), datetime(2027, 6, 19, 2))
EHBO_POST = Dienst("EHBO-post zaterdag", 18, True, 2, datetime(2027, 6, 19, 12), datetime(2027, 6, 20, 0))


def vrijwilliger(leeftijd, heeft_ehbo=False, ehbo=None):
    return Vrijwilliger(
        naam="Sanne",
        email="sanne@voorbeeld.nl",
        team="bar",
        geboortedatum=None if leeftijd is None else geboren_bij_leeftijd(leeftijd),
        ehbo=ehbo or ("ja" if heeft_ehbo else "nee"),
    )


def test_volwassene_kan_bardienst_draaien():
    uitkomst, reden = beoordeel(vrijwilliger(22), BARDIENST)
    assert uitkomst == "Kan ingedeeld worden"


def test_achttienjarige_kan_bardienst_draaien():
    uitkomst, reden = beoordeel(vrijwilliger(18), BARDIENST)
    assert uitkomst == "Kan ingedeeld worden"


def test_zeventienjarige_kan_geen_bardienst_draaien():
    uitkomst, reden = beoordeel(vrijwilliger(17), BARDIENST)
    assert uitkomst == "Kan niet"
    assert "18" in reden


def test_zonder_geboortedatum_is_er_onvoldoende_informatie():
    uitkomst, reden = beoordeel(vrijwilliger(None), BARDIENST)
    assert uitkomst == "Onvoldoende informatie"
    assert "geboortedatum" in reden


def test_zonder_ehbo_diploma_geen_ehbo_post():
    uitkomst, reden = beoordeel(vrijwilliger(30), EHBO_POST)
    assert uitkomst == "Kan niet"
    assert "EHBO" in reden


def test_met_ehbo_diploma_wel_ehbo_post():
    uitkomst, reden = beoordeel(vrijwilliger(30, heeft_ehbo=True), EHBO_POST)
    assert uitkomst == "Kan ingedeeld worden"


def test_volle_dienst_kan_niet():
    uitkomst, reden = beoordeel(vrijwilliger(30), BARDIENST, bezet=3)
    assert uitkomst == "Kan niet"
    assert "vol" in reden


def test_aantal_dat_de_bardienst_kan_draaien():
    vrijwilligers = [vrijwilliger(22), vrijwilliger(17), vrijwilliger(None)]
    assert aantal_dat_kan(BARDIENST, vrijwilligers, Rooster()) == 1


def test_volle_dienst_gaat_voor_ontbrekend_ehbo_diploma():
    uitkomst, reden = beoordeel(vrijwilliger(30), EHBO_POST, bezet=2)
    assert uitkomst == "Kan niet"
    assert "vol" in reden


def test_ontbrekend_ehbo_diploma_gaat_voor_onbekende_leeftijd():
    uitkomst, reden = beoordeel(vrijwilliger(None), EHBO_POST)
    assert uitkomst == "Kan niet"
    assert "EHBO" in reden


def test_telling_per_uitkomst():
    vrijwilligers = [vrijwilliger(22), vrijwilliger(30), vrijwilliger(17), vrijwilliger(None)]
    assert telling(BARDIENST, vrijwilligers, Rooster()) == {
        "Ingeroosterd": 0,
        "Kan ingedeeld worden": 2,
        "Onvoldoende informatie": 1,
        "Kan niet": 1,
    }


def test_onbekend_ehbo_diploma_telt_als_nee():
    uitkomst, reden = beoordeel(vrijwilliger(30, ehbo="onbekend"), EHBO_POST)
    assert uitkomst == "Kan niet"
    assert "telt als nee" in reden


def test_wie_op_de_dag_zelf_jarig_is_telt_als_een_jaar_ouder():
    assert leeftijd_op(date(2009, 6, 19), date(2027, 6, 19)) == 18


def test_wie_een_dag_later_jarig_is_telt_nog_niet_als_ouder():
    assert leeftijd_op(date(2009, 6, 19), date(2027, 6, 18)) == 17


def test_overlappende_dienst_kan_niet():
    kassa = Dienst("Kassa zaterdag", 16, False, 2, datetime(2027, 6, 19, 11), datetime(2027, 6, 19, 19))
    uitkomst, reden = beoordeel(vrijwilliger(30, heeft_ehbo=True), EHBO_POST, eigen_diensten=[kassa])
    assert uitkomst == "Kan niet"
    assert "Kassa zaterdag" in reden


def test_aansluitende_diensten_overlappen_niet():
    na_de_bar = Dienst("Schoonmaak zaterdag", 16, False, 1, datetime(2027, 6, 19, 2), datetime(2027, 6, 19, 6))
    assert not overlapt(BARDIENST, na_de_bar)


def test_overlap_na_middernacht_telt_ook():
    nachtploeg = Dienst("Nachtploeg", 18, False, 1, datetime(2027, 6, 19, 1), datetime(2027, 6, 19, 6))
    assert overlapt(BARDIENST, nachtploeg)


def test_wie_al_op_de_dienst_staat_is_ingeroosterd():
    sanne = vrijwilliger(22)
    sanne.id = 1
    dienst = dienst_met_id("bar-vrijdagavond")
    assert dienst
    assert Rooster({dienst.id: [1]}).beoordeel(sanne, dienst)[0] == "Ingeroosterd"
