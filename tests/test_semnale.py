import dataclasses
from pathlib import Path

from verificator.anaf import parseaza_raspuns
from verificator.semnale import semnale

RASPUNS = (Path(__file__).parent / "date" / "anaf_raspuns_real.json").read_bytes()
ACTIVA, INACTIVA = parseaza_raspuns(RASPUNS).gasite


def test_firma_inactiva_are_semnal_de_pericol():
    niveluri = [s.nivel for s in semnale(INACTIVA)]
    assert "pericol" in niveluri


def test_firma_in_regula_nu_are_semnale():
    assert semnale(ACTIVA) == []


def test_firma_radiata_are_semnal_de_pericol():
    radiata = dataclasses.replace(ACTIVA, data_radiere="2025-01-01")
    niveluri = [s.nivel for s in semnale(radiata)]
    assert "pericol" in niveluri


def test_firma_neplatitoare_de_tva_are_semnal_info():
    neplatitoare = dataclasses.replace(ACTIVA, platitor_tva=False)
    niveluri = [s.nivel for s in semnale(neplatitoare)]
    assert "info" in niveluri


def test_firma_inactiva_fara_data_nu_afiseaza_din_punct():
    inactiva_fara_data = dataclasses.replace(ACTIVA, inactiv=True, data_inactivare="")
    rezultat = semnale(inactiva_fara_data)
    assert rezultat[0].nivel == "pericol"
    assert "din ." not in rezultat[0].mesaj