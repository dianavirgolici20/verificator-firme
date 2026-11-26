"""Linia de comandă:  python -m verificator 14399840 RO12345674 [--data 2026-11-26]"""

from __future__ import annotations

import argparse
import sys
from datetime import date

from .anaf import ClientAnaf, EroareAnaf, Firma
from .cui import CuiInvalid
from .semnale import semnale

ETICHETE = {
    "pericol": "⚠ ATENȚIE:",
    "info":    "ℹ Info:    ",
}


def da_nu(valoare: bool) -> str:
    return "da" if valoare else "nu"


def formateaza(f: Firma) -> str:
    randuri = [
        f"{f.denumire} (CUI {f.cui})",
        f"  Adresă:            {f.adresa}",
        f"  Nr. Reg. Com.:     {f.nr_reg_com or '-'}",
        f"  Stare:             {f.stare or '-'}",
        f"  Cod CAEN:          {f.cod_caen or '-'}",
        f"  Plătitor de TVA:   {da_nu(f.platitor_tva)}",
        f"  TVA la încasare:   {da_nu(f.tva_la_incasare)}",
        f"  Split TVA:         {da_nu(f.split_tva)}",
        f"  RO e-Factura:      {da_nu(f.e_factura)}",
        f"  Inactivă:          {da_nu(f.inactiv)}" + (f" (din {f.data_inactivare})" if f.inactiv else ""),
    ]
    if f.data_radiere:
        randuri.append(f"  Radiată:           {f.data_radiere}")

    for semnal in semnale(f):
        randuri.append(f"  {ETICHETE[semnal.nivel]} {semnal.mesaj}")
    return "\n".join(randuri)


def main(argv: list[str] | None = None, client: ClientAnaf | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m verificator",
                                     description="Verifică firme la ANAF după CUI.")
    parser.add_argument("cui", nargs="+", help="unul sau mai multe CUI-uri (cu sau fără RO)")
    parser.add_argument("--data", type=date.fromisoformat, default=None,
                        help="data verificării, AAAA-LL-ZZ (implicit: azi)")
    args = parser.parse_args(argv)

    client = client or ClientAnaf()
    try:
        rezultat = client.interogheaza(args.cui, args.data)
    except CuiInvalid as e:
        print(f"CUI invalid: {e}", file=sys.stderr)
        return 2
    except EroareAnaf as e:
        print(f"Eroare ANAF: {e}", file=sys.stderr)
        return 1

    for f in rezultat.gasite:
        print(formateaza(f))
        print()
    for cui in rezultat.negasite:
        print(f"CUI {cui}: nu există în baza de date ANAF.\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())