# Verificator de firme

Verifică rapid firmele din România după CUI, folosind datele publice ANAF: dacă firma
există, e activă, e plătitoare de TVA și e înscrisă în RO e-Factura.

**Pentru cine:** freelanceri (PFA) și firme mici care vor să-și verifice clienții și
furnizorii înainte să emită o factură sau să semneze un contract. Azi, verificarea se face
de mână, pe site-ul ANAF, firmă cu firmă.

## Rulare

Ai nevoie de Python 3.10 sau mai nou.

```bash
pip install -r requirements-dev.txt
```

**Pagina web:**

```bash
python -m verificator.server
```

Apoi deschizi în browser http://127.0.0.1:5000

**Linia de comandă:**

```bash
python -m verificator RO14399840
python -m verificator 14399840 12345674 --data 2026-11-01
```

**Teste:**

```bash
pytest
```

## Ce face acum

- [x] Validează CUI-ul local (cifra de control), înainte de orice apel la ANAF
- [x] Verifică până la 100 de firme într-o singură cerere la ANAF
- [x] Afișează: denumire, adresă, stare, CAEN, TVA, TVA la încasare, split TVA, e-Factura, inactivitate
- [x] Semnale de atenție: firmă inactivă sau radiată (pericol), neplătitoare de TVA (info)
- [x] Server web cu API (`POST /api/verifica`)
- [ ] Pagina web
- [ ] Verificare în lot dintr-un fișier CSV (cu respectarea limitei de o cerere pe secundă)
- [ ] Cache local (SQLite)
- [ ] Conversia facturilor din EUR în RON la cursul BNR

## Cum circulă datele

```
CUI tastat ──► validare locală ──► cerere POST la ANAF ──► parsare ──► Firma ──► afișare
 "RO 1439..."   (cui.py)            (anaf.py, transport)    (anaf.py)   (dataclass)  (__main__.py)
                   │                        │
                   └─ CUI greșit:           └─ rețea căzută / ANAF 5xx:
                      mesaj clar, cod 2        mesaj clar, cod 1
```

## Structura

```
verificator/
  cui.py        validarea CUI (algoritmul cifrei de control)
  anaf.py       clientul ANAF: cererea, parsarea, erorile
  semnale.py    semnalele de atenție
  server.py     serverul web (Flask) și API-ul pentru pagină
  __main__.py   linia de comandă
web/            pagina web (HTML, CSS, JavaScript)
tests/
  date/         răspunsuri ANAF de exemplu (date fictive), vezi tests/date/README.md
  test_*.py     teste, fără rețea
docs/decizii/   deciziile tehnice și motivele lor
```

## Sursa datelor

Serviciul web public ANAF pentru registrul plătitorilor de TVA, versiunea 9:
`POST https://webservicesp.anaf.ro/api/PlatitorTvaRest/v9/tva`

- fără autentificare;
- maximum 100 de CUI-uri per cerere și maximum o cerere pe secundă;
- documentația: [servicii web sincrone ANAF](https://static.anaf.ro/static/10/Anaf/Informatii_R/Servicii_web/servicii_sincron.html).

## Decizii tehnice

| | Decizie |
|---|---|
| [001](docs/decizii/001-fara-dependente-externe.md) | Doar biblioteca standard Python (`urllib`), fără `requests` |
| [002](docs/decizii/002-transport-injectabil.md) | Transportul HTTP e un parametru, ca testele să ruleze fără rețea |
| [003](docs/decizii/003-documentatie-vs-realitate.md) | Acceptăm și formatul din documentație, și pe cel trimis efectiv de ANAF |
| [004](docs/decizii/004-validare-cui-locala.md) | Validăm CUI-ul local, înainte de apel |
| [005](docs/decizii/005-e-factura-nu-e-semnal.md) | Câmpul e-Factura nu e semnal de atenție |
| [006](docs/decizii/006-flask-pentru-pagina-web.md) | Flask pentru serverul web |
