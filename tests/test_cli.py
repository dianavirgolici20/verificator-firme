from pathlib import Path

from verificator.__main__ import main
from verificator.anaf import AnafIndisponibil, ClientAnaf

RASPUNS = (Path(__file__).parent / "date" / "anaf_raspuns_real.json").read_bytes()


def client_fals(status=200, corp=RASPUNS, eroare=None):
    def transport(url, corp_cerere, timeout):
        if eroare:
            raise eroare
        return status, corp
    return ClientAnaf(transport)


def test_afiseaza_firmele_gasite_si_negasite(capsys):
    cod = main(["RO12345674", "76543210", "24681350"], client=client_fals())
    iesire = capsys.readouterr().out
    assert cod == 0
    assert "EXEMPLU SOFTWARE SRL (CUI 12345674)" in iesire
    assert "Inactivă:          da (din 2025-06-10)" in iesire
    assert "CUI 24681350: nu există" in iesire
    assert "⚠ ATENȚIE: Firma e inactivă din 2025-06-10." in iesire
    assert "ℹ Info:" in iesire


def test_cui_invalid_cod_2_si_mesaj(capsys):
    assert main(["12345675"], client=client_fals()) == 2
    assert "Cifra de control" in capsys.readouterr().err


def test_anaf_cazut_cod_1_si_mesaj(capsys):
    assert main(["12345674"], client=client_fals(eroare=AnafIndisponibil("timeout"))) == 1
    assert "Eroare ANAF" in capsys.readouterr().err

