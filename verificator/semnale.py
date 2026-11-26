"""Semnale de atenție pentru o firmă."""

from dataclasses import dataclass

from .anaf import Firma


@dataclass(frozen=True)
class Semnal:
    nivel: str      # "pericol" sau "info"
    mesaj: str


def semnale(firma: Firma) -> list[Semnal]:
    rezultat = []

    if firma.inactiv:
        if firma.data_inactivare:
            mesaj = f"Firma e inactivă din {firma.data_inactivare}."
        else:
            mesaj = "Firma e inactivă."
        rezultat.append(Semnal("pericol", mesaj))

    if firma.data_radiere:
        rezultat.append(Semnal("pericol", f"Firma a fost radiată la {firma.data_radiere}."))

    if not firma.platitor_tva:
        rezultat.append(Semnal("info", "Firma nu e plătitoare de TVA. Factura se face fără TVA."))

    return rezultat