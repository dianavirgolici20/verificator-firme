"""Client pentru serviciul web public ANAF (registrul plătitorilor de TVA, v9).

Serviciul: POST https://webservicesp.anaf.ro/api/PlatitorTvaRest/v9/tva
  - fără autentificare
  - corp: listă JSON [{"cui": 14399840, "data": "2026-11-26"}, ...]
  - maximum 100 de CUI-uri per cerere, maximum o cerere pe secundă

Diferențe între documentația oficială și răspunsurile reale (tratate mai jos):
  - documentația arată un înveliș {"cod": 200, "message": "SUCCESS", ...};
    răspunsurile reale încep direct cu "found" și "notFound"
  - documentația arată "perioade_TVA" ca obiect; răspunsurile reale îl trimit ca listă
  - câmpurile de stare sunt booleene, iar datele lipsă vin ca șiruri goale

Transportul HTTP e un parametru, ca să putem testa parsarea cu răspunsuri înregistrate,
fără rețea.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import date
from typing import Callable, Iterable

from .cui import valideaza

URL_TVA = "https://webservicesp.anaf.ro/api/PlatitorTvaRest/v9/tva"
MAXIM_CUI_PE_CERERE = 100
TIMEOUT_SECUNDE = 10

# transport(url, corp_bytes, timeout) -> (status_http, corp_raspuns_bytes)
Transport = Callable[[str, bytes, float], tuple[int, bytes]]


class EroareAnaf(Exception):
    """Baza pentru erorile legate de ANAF."""


class AnafIndisponibil(EroareAnaf):
    """Serviciul nu răspunde (rețea, timeout, eroare de server)."""


class RaspunsInvalid(EroareAnaf):
    """ANAF a răspuns, dar nu în formatul așteptat."""


@dataclass(frozen=True)
class Firma:
    cui: int
    data_interogarii: str
    denumire: str
    adresa: str
    nr_reg_com: str
    stare: str                      # ex. "INREGISTRAT din data 07.10.2002"
    data_inregistrare: str
    cod_caen: str
    forma_juridica: str
    platitor_tva: bool
    tva_la_incasare: bool
    split_tva: bool
    inactiv: bool
    data_inactivare: str
    data_reactivare: str
    data_radiere: str
    e_factura: bool                 # înscrisă în Registrul RO e-Factura


@dataclass(frozen=True)
class RezultatInterogare:
    gasite: list[Firma]
    negasite: list[int]             # CUI-uri valide, dar pe care ANAF nu le are


# ---- transportul HTTP real -----------------------------------------------------

def transport_urllib(url: str, corp: bytes, timeout: float) -> tuple[int, bytes]:
    cerere = urllib.request.Request(
        url, data=corp, method="POST",
        headers={"Content-Type": "application/json", "Accept": "application/json"})
    try:
        with urllib.request.urlopen(cerere, timeout=timeout) as raspuns:
            return raspuns.status, raspuns.read()
    except urllib.error.HTTPError as e:      # 4xx / 5xx: avem totuși un corp de citit
        return e.code, e.read()
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        raise AnafIndisponibil(f"Nu am putut contacta ANAF: {e}") from e


# ---- parsarea --------------------------------------------------------------------

def _text(sectiune: dict, cheie: str) -> str:
    valoare = sectiune.get(cheie)
    return "" if valoare is None else str(valoare).strip()


def _bool(sectiune: dict, cheie: str) -> bool:
    """Câmpurile de stare sunt booleene în răspunsurile reale; acceptăm și
    "true"/"false" ca text, cum apar în documentație."""
    valoare = sectiune.get(cheie)
    if isinstance(valoare, bool):
        return valoare
    if isinstance(valoare, str):
        return valoare.strip().lower() == "true"
    return False


def parseaza_firma(element: dict) -> Firma:
    try:
        generale = element["date_generale"]
    except (KeyError, TypeError) as e:
        raise RaspunsInvalid(f"Lipsește secțiunea 'date_generale': {element!r:.200}") from e

    tva = element.get("inregistrare_scop_Tva") or {}
    rtvai = element.get("inregistrare_RTVAI") or {}
    inactiv = element.get("stare_inactiv") or {}
    split = element.get("inregistrare_SplitTVA") or {}

    try:
        cui = int(generale["cui"])
    except (KeyError, TypeError, ValueError) as e:
        raise RaspunsInvalid(f"CUI lipsă sau invalid în răspuns: {generale!r:.200}") from e

    return Firma(
        cui=cui,
        data_interogarii=_text(generale, "data"),
        denumire=_text(generale, "denumire"),
        adresa=_text(generale, "adresa"),
        nr_reg_com=_text(generale, "nrRegCom"),
        stare=_text(generale, "stare_inregistrare"),
        data_inregistrare=_text(generale, "data_inregistrare"),
        cod_caen=_text(generale, "cod_CAEN"),
        forma_juridica=_text(generale, "forma_juridica"),
        platitor_tva=_bool(tva, "scpTVA"),
        tva_la_incasare=_bool(rtvai, "statusTvaIncasare"),
        split_tva=_bool(split, "statusSplitTVA"),
        inactiv=_bool(inactiv, "statusInactivi"),
        data_inactivare=_text(inactiv, "dataInactivare"),
        data_reactivare=_text(inactiv, "dataReactivare"),
        data_radiere=_text(inactiv, "dataRadiere"),
        e_factura=_bool(generale, "statusRO_e_Factura"),
    )


def parseaza_raspuns(corp: bytes) -> RezultatInterogare:
    try:
        date_ = json.loads(corp)
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        raise RaspunsInvalid(f"ANAF nu a trimis JSON valid: {corp[:200]!r}") from e
    if not isinstance(date_, dict) or "found" not in date_:
        raise RaspunsInvalid(f"Lipsește câmpul 'found' din răspuns: {str(date_)[:200]}")

    # învelișul cod/message poate lipsi (răspunsuri reale) sau poate exista (documentație)
    if "cod" in date_ and date_["cod"] != 200:
        raise RaspunsInvalid(f"ANAF a răspuns cu cod {date_['cod']}: {date_.get('message')}")

    gasite = [parseaza_firma(e) for e in date_.get("found") or []]
    negasite = [int(x) for x in date_.get("notFound") or []]
    return RezultatInterogare(gasite, negasite)


# ---- clientul ----------------------------------------------------------------------

class ClientAnaf:
    def __init__(self, transport: Transport = transport_urllib, url: str = URL_TVA,
                 timeout: float = TIMEOUT_SECUNDE):
        self._transport = transport
        self._url = url
        self._timeout = timeout

    def interogheaza(self, cuiuri: Iterable[str | int], data: date | None = None) -> RezultatInterogare:
        """Verifică până la 100 de CUI-uri într-o singură cerere.
        CUI-urile sunt validate local întâi (ridică CuiInvalid la primul greșit)."""
        lista = list(dict.fromkeys(valideaza(c) for c in cuiuri))   # fără duplicate, ordinea păstrată
        if not lista:
            return RezultatInterogare([], [])
        if len(lista) > MAXIM_CUI_PE_CERERE:
            raise ValueError(f"ANAF acceptă maximum {MAXIM_CUI_PE_CERERE} de CUI-uri per cerere "
                             f"(ai trimis {len(lista)}).")

        ziua = (data or date.today()).isoformat()
        corp = json.dumps([{"cui": c, "data": ziua} for c in lista]).encode()
        status, raspuns = self._transport(self._url, corp, self._timeout)

        if status == 404:
            # nicio firmă găsită: unele servicii ANAF răspund așa în loc de 200 cu "found": []
            try:
                return parseaza_raspuns(raspuns)
            except RaspunsInvalid:
                return RezultatInterogare([], lista)
        if status >= 500:
            raise AnafIndisponibil(f"ANAF a răspuns cu eroare de server ({status}).")
        if status != 200:
            raise RaspunsInvalid(f"ANAF a răspuns cu status {status}: {raspuns[:200]!r}")
        return parseaza_raspuns(raspuns)

    def firma(self, cui: str | int, data: date | None = None) -> Firma | None:
        """Verifică un singur CUI. Întoarce None dacă ANAF nu are firma."""
        rezultat = self.interogheaza([cui], data)
        return rezultat.gasite[0] if rezultat.gasite else None
