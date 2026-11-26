"""Validarea codului unic de înregistrare (CUI / CIF) al firmelor din România.

Validăm local, înainte de orice apel la ANAF: un CUI greșit tastat e prins imediat,
fără să consumăm din limita de o cerere pe secundă a serviciului.

Algoritmul cifrei de control:
  1. Ultima cifră a CUI-ului este cifra de control.
  2. Celelalte cifre se completează cu zerouri la stânga până la 9 cifre.
  3. Se înmulțește fiecare cifră cu cheia 7 5 3 2 1 7 5 3 2 și se adună rezultatele.
  4. Suma se înmulțește cu 10, apoi se ia restul împărțirii la 11.
  5. Dacă restul e 10, cifra de control este 0; altfel este chiar restul.
"""

from __future__ import annotations

CHEIE = (7, 5, 3, 2, 1, 7, 5, 3, 2)
LUNGIME_MIN = 2
LUNGIME_MAX = 10


class CuiInvalid(ValueError):
    """CUI-ul nu are formatul corect sau cifra de control nu se potrivește."""


def cifra_de_control(cifre_fara_control: str) -> int:
    """Calculează cifra de control pentru un CUI fără ultima cifră."""
    completat = cifre_fara_control.zfill(len(CHEIE))
    suma = sum(int(c) * k for c, k in zip(completat, CHEIE))
    rest = suma * 10 % 11
    return 0 if rest == 10 else rest


def normalizeaza(text: str) -> str:
    """Scoate spațiile și prefixul RO: ' ro 14399840 ' -> '14399840'.
    Nu verifică cifra de control; pentru asta folosește valideaza()."""
    curat = "".join(text.split()).upper()
    if curat.startswith("RO"):
        curat = curat[2:]
    return curat


def valideaza(text: str) -> int:
    """Întoarce CUI-ul ca număr dacă e valid, altfel ridică CuiInvalid cu un mesaj clar."""
    if not isinstance(text, str):
        text = str(text)
    cui = normalizeaza(text)
    if not cui:
        raise CuiInvalid("CUI-ul este gol.")
    if not cui.isdigit():
        raise CuiInvalid(f"CUI-ul poate conține doar cifre (opțional cu prefixul RO): {text!r}")
    if not LUNGIME_MIN <= len(cui) <= LUNGIME_MAX:
        raise CuiInvalid(f"CUI-ul trebuie să aibă între {LUNGIME_MIN} și {LUNGIME_MAX} cifre: {text!r}")
    asteptat = cifra_de_control(cui[:-1])
    if int(cui[-1]) != asteptat:
        raise CuiInvalid(f"Cifra de control nu se potrivește pentru {text!r} "
                         f"(ar trebui să fie {asteptat}). Verifică dacă ai tastat corect.")
    return int(cui)


def este_valid(text: str) -> bool:
    try:
        valideaza(text)
        return True
    except CuiInvalid:
        return False
