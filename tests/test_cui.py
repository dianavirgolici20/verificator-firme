import pytest

from verificator.cui import CuiInvalid, cifra_de_control, este_valid, normalizeaza, valideaza


# ---- cifra de control ---------------------------------------------------------

def test_cifra_de_control_exemplu_calculat_de_mana():
    # 1439984 -> 001439984
    # 0*7 + 0*5 + 1*3 + 4*2 + 3*1 + 9*7 + 9*5 + 8*3 + 4*2 = 154
    # 154 * 10 % 11 = 0
    assert cifra_de_control("1439984") == 0


def test_restul_10_devine_0():
    # cautam un numar pentru care suma*10 % 11 == 10 si verificam ca rezultatul e 0
    for n in range(1, 10_000):
        corp = str(n)
        suma = sum(int(c) * k for c, k in zip(corp.zfill(9), (7, 5, 3, 2, 1, 7, 5, 3, 2)))
        if suma * 10 % 11 == 10:
            assert cifra_de_control(corp) == 0
            return
    pytest.fail("nu am gasit niciun caz cu restul 10")


# ---- CUI-uri valide -------------------------------------------------------------

@pytest.mark.parametrize("text, cui", [
    ("14399840", 14399840),
    ("RO14399840", 14399840),
    ("ro14399840", 14399840),
    (" RO 14399840 ", 14399840),
    ("RO 143 998 40", 14399840),
])
def test_formate_acceptate(text, cui):
    assert valideaza(text) == cui


def test_accepta_si_numar():
    assert valideaza(14399840) == 14399840


def test_orice_corp_cu_cifra_lui_de_control_e_valid():
    for corp in ["1", "12", "123456", "99999999", "123456789"]:
        assert este_valid(corp + str(cifra_de_control(corp)))


# ---- CUI-uri invalide -------------------------------------------------------------

@pytest.mark.parametrize("text, fragment", [
    ("", "gol"),
    ("   ", "gol"),
    ("RO", "gol"),
    ("14399A40", "doar cifre"),
    ("1", "între 2 și 10"),
    ("12345678901", "între 2 și 10"),
    ("14399841", "Cifra de control"),      # ultima cifra schimbata
    ("14399480", "Cifra de control"),      # doua cifre inversate (greseala tipica de tastare)
])
def test_mesaje_clare_pentru_cui_invalid(text, fragment):
    with pytest.raises(CuiInvalid, match=fragment):
        valideaza(text)


def test_mesajul_spune_ce_cifra_era_de_asteptat():
    with pytest.raises(CuiInvalid, match="ar trebui să fie 0"):
        valideaza("14399841")


def test_normalizeaza_nu_valideaza():
    assert normalizeaza(" ro 123 ") == "123"
