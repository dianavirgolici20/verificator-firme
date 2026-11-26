import json
from datetime import date
from pathlib import Path

import pytest

from verificator.anaf import (MAXIM_CUI_PE_CERERE, URL_TVA, AnafIndisponibil, ClientAnaf,
                              RaspunsInvalid, parseaza_raspuns)
from verificator.cui import CuiInvalid

DATE = Path(__file__).parent / "date"
ACTIVA, INACTIVA, NEGASITA = 12345674, 76543210, 24681350   # CUI-uri fictive, cu cifra de control valida


def fisier(nume: str) -> bytes:
    return (DATE / nume).read_bytes()


class TransportFals:
    """Inlocuieste reteaua: intoarce un raspuns fix si retine ce s-a trimis."""

    def __init__(self, status=200, corp=b"", eroare=None):
        self.status, self.corp, self.eroare = status, corp, eroare
        self.cereri = []

    def __call__(self, url, corp, timeout):
        self.cereri.append({"url": url, "corp": json.loads(corp), "timeout": timeout})
        if self.eroare:
            raise self.eroare
        return self.status, self.corp


# ---- parsarea ---------------------------------------------------------------------

def test_formatul_real_fara_invelis_si_cu_perioade_ca_lista():
    r = parseaza_raspuns(fisier("anaf_raspuns_real.json"))
    assert [f.cui for f in r.gasite] == [ACTIVA, INACTIVA]
    assert r.negasite == [NEGASITA]


def test_firma_activa_platitoare_de_tva():
    f = parseaza_raspuns(fisier("anaf_raspuns_real.json")).gasite[0]
    assert f.denumire == "EXEMPLU SOFTWARE SRL"
    assert f.platitor_tva and f.e_factura
    assert not f.inactiv and not f.tva_la_incasare and not f.split_tva
    assert f.cod_caen == "6201"
    assert f.data_inactivare == ""


def test_firma_inactiva():
    f = parseaza_raspuns(fisier("anaf_raspuns_real.json")).gasite[1]
    assert f.inactiv and f.data_inactivare == "2025-06-10"
    assert not f.platitor_tva and not f.e_factura


def test_formatul_din_documentatie_da_acelasi_rezultat():
    """Documentatia: invelis cod/message, perioade_TVA obiect, stari ca text.
    Trebuie sa obtinem aceeasi firma ca din formatul real."""
    doc = parseaza_raspuns(fisier("anaf_raspuns_documentatie.json")).gasite[0]
    real = parseaza_raspuns(fisier("anaf_raspuns_real.json")).gasite[0]
    assert doc == real


@pytest.mark.parametrize("corp, fragment", [
    (b"<html>Service Unavailable</html>", "JSON valid"),
    (b"[]", "found"),
    (b'{"cod": 500, "message": "EROARE", "found": []}', "cod 500"),
    (b'{"found": [{"fara_date_generale": {}}]}', "date_generale"),
    (b'{"found": [{"date_generale": {"cui": "abc"}}]}', "CUI lipsă sau invalid"),
])
def test_raspunsuri_stricate_dau_erori_clare(corp, fragment):
    with pytest.raises(RaspunsInvalid, match=fragment):
        parseaza_raspuns(corp)


def test_campuri_lipsa_nu_strica_parsarea():
    minim = b'{"found": [{"date_generale": {"cui": 12345674}}], "notFound": []}'
    f = parseaza_raspuns(minim).gasite[0]
    assert f.cui == ACTIVA and f.denumire == "" and f.platitor_tva is False


# ---- cererea trimisa ----------------------------------------------------------------

def test_cererea_are_formatul_cerut_de_anaf():
    t = TransportFals(corp=fisier("anaf_raspuns_real.json"))
    ClientAnaf(t).interogheaza(["RO12345674", 76543210], data=date(2026, 11, 26))
    cerere = t.cereri[0]
    assert cerere["url"] == URL_TVA
    assert cerere["corp"] == [{"cui": 12345674, "data": "2026-11-26"},
                              {"cui": 76543210, "data": "2026-11-26"}]
    assert cerere["timeout"] >= 10


def test_duplicatele_se_trimit_o_singura_data():
    t = TransportFals(corp=fisier("anaf_raspuns_real.json"))
    ClientAnaf(t).interogheaza(["12345674", "RO12345674", " 12345674 "])
    assert len(t.cereri[0]["corp"]) == 1


def test_cui_invalid_nu_ajunge_la_anaf():
    t = TransportFals()
    with pytest.raises(CuiInvalid):
        ClientAnaf(t).interogheaza(["12345674", "12345675"])
    assert t.cereri == []


def test_lista_goala_nu_face_cerere():
    t = TransportFals()
    assert ClientAnaf(t).interogheaza([]).gasite == []
    assert t.cereri == []


def test_mai_mult_de_100_de_cuiuri_e_refuzat():
    from verificator.cui import cifra_de_control
    cuiuri = [f"{n}{cifra_de_control(str(n))}" for n in range(1000, 1000 + MAXIM_CUI_PE_CERERE + 1)]
    t = TransportFals()
    with pytest.raises(ValueError, match="maximum 100"):
        ClientAnaf(t).interogheaza(cuiuri)
    assert t.cereri == []


# ---- statusuri HTTP si erori de retea ------------------------------------------------

def test_o_singura_firma():
    t = TransportFals(corp=fisier("anaf_raspuns_real.json"))
    assert ClientAnaf(t).firma("RO12345674").denumire == "EXEMPLU SOFTWARE SRL"


def test_404_inseamna_firma_negasita_nu_eroare():
    t = TransportFals(status=404, corp=fisier("anaf_raspuns_404.json"))
    r = ClientAnaf(t).interogheaza([NEGASITA])
    assert r.gasite == [] and r.negasite == [NEGASITA]


def test_404_fara_corp_json_tot_inseamna_negasita():
    t = TransportFals(status=404, corp=b"Not Found")
    assert ClientAnaf(t).firma(NEGASITA) is None


def test_eroare_de_server_inseamna_anaf_indisponibil():
    t = TransportFals(status=503, corp=b"")
    with pytest.raises(AnafIndisponibil, match="503"):
        ClientAnaf(t).firma(ACTIVA)


def test_alt_status_neasteptat_e_raspuns_invalid():
    t = TransportFals(status=400, corp=b"Bad Request")
    with pytest.raises(RaspunsInvalid, match="400"):
        ClientAnaf(t).firma(ACTIVA)


def test_retea_cazuta_inseamna_anaf_indisponibil():
    t = TransportFals(eroare=AnafIndisponibil("timeout"))
    with pytest.raises(AnafIndisponibil):
        ClientAnaf(t).firma(ACTIVA)
