import json
from pathlib import Path

import pytest

from verificator.anaf import AnafIndisponibil, ClientAnaf
from verificator.server import create_app

RASPUNS = (Path(__file__).parent / "date" / "anaf_raspuns_real.json").read_bytes()


class TransportFals:
    def __init__(self, status=200, corp=RASPUNS, eroare=None):
        self.status, self.corp, self.eroare = status, corp, eroare
        self.cereri = []

    def __call__(self, url, corp, timeout):
        self.cereri.append(json.loads(corp))
        if self.eroare:
            raise self.eroare
        return self.status, self.corp


@pytest.fixture
def transport():
    return TransportFals()


@pytest.fixture
def browser(transport):
    app = create_app(ClientAnaf(transport))
    return app.test_client()


def test_verifica_intoarce_firme_cu_semnale(browser):
    r = browser.post("/api/verifica", json={"cuiuri": ["RO12345674", "76543210", "24681350"]})
    assert r.status_code == 200
    date = r.get_json()
    assert [f["cui"] for f in date["firme"]] == [12345674, 76543210]
    assert date["firme"][0]["semnale"] == []
    assert date["firme"][1]["semnale"][0] == {"nivel": "pericol", "mesaj": "Firma e inactivă din 2025-06-10."}
    assert date["negasite"] == [24681350]
    assert date["erori"] == []


def test_cui_invalid_apare_la_erori_iar_celelalte_sunt_verificate(browser, transport):
    r = browser.post("/api/verifica", json={"cuiuri": ["RO12345674", "12345675"]})
    date = r.get_json()
    assert r.status_code == 200
    assert date["erori"][0]["cui"] == "12345675"
    assert "Cifra de control" in date["erori"][0]["mesaj"]
    assert transport.cereri[0] == [{"cui": 12345674, "data": transport.cereri[0][0]["data"]}]


def test_doar_cuiuri_invalide_nu_ajung_la_anaf(browser, transport):
    r = browser.post("/api/verifica", json={"cuiuri": ["12345675"]})
    assert r.status_code == 200
    assert r.get_json()["firme"] == []
    assert transport.cereri == []


def test_randurile_goale_sunt_ignorate(browser, transport):
    r = browser.post("/api/verifica", json={"cuiuri": ["RO12345674", "", "  "]})
    assert r.status_code == 200
    assert r.get_json()["erori"] == []


@pytest.mark.parametrize("corp", [None, {}, {"cuiuri": "RO12345674"}, {"cuiuri": []}, {"cuiuri": [""]}])
def test_cereri_gresite_primesc_400_cu_mesaj(browser, corp):
    r = browser.post("/api/verifica", json=corp) if corp is not None else browser.post("/api/verifica", data="nu e json")
    assert r.status_code == 400
    assert r.get_json()["eroare"]


def test_anaf_cazut_da_503_cu_mesaj_prietenos():
    app = create_app(ClientAnaf(TransportFals(eroare=AnafIndisponibil("timeout"))))
    r = app.test_client().post("/api/verifica", json={"cuiuri": ["RO12345674"]})
    assert r.status_code == 503
    assert "încearcă din nou" in r.get_json()["eroare"].lower()


def test_raspuns_stricat_de_la_anaf_da_502():
    app = create_app(ClientAnaf(TransportFals(corp=b"<html>eroare</html>")))
    r = app.test_client().post("/api/verifica", json={"cuiuri": ["RO12345674"]})
    assert r.status_code == 502


def test_pagina_principala_se_incarca(browser):
    r = browser.get("/")
    assert r.status_code == 200
    assert b"<html" in r.data.lower()

def test_raspunsul_declara_utf8_pentru_diacritice(browser):
    r = browser.post("/api/verifica", json={"cuiuri": ["12345675"]})
    assert r.headers["Content-Type"] == "application/json; charset=utf-8"
    assert "potrivește" in r.get_data(as_text=True)
