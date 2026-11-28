# Verificator de firme

A quick way to check Romanian companies by their tax ID (CUI), using public data from
ANAF, the Romanian tax authority: whether the company exists, whether it is active and
whether it is registered for VAT.

**Who it's for:** freelancers and small businesses who want to check a client or supplier
before issuing an invoice or signing a contract. Today this is done by hand on the ANAF
website, one company at a time.

## Running it

You need Python 3.10 or newer.

```bash
pip install -r requirements-dev.txt
```

**Web page:**

```bash
python -m verificator.server
```

Then open http://127.0.0.1:5000 in your browser.

**Command line:**

```bash
python -m verificator RO14399840
python -m verificator 14399840 12345674 --data 2026-11-01
```

**Tests:**

```bash
pytest
```

The interface text is in Romanian, since the app is meant for Romanian users.

## Features

- [x] Validates the CUI locally (check digit) before calling ANAF
- [x] Checks up to 100 companies in a single ANAF request
- [x] Shows name, address, status, activity code (CAEN), VAT, cash-basis VAT, split VAT, inactivity
- [x] Warning signals: inactive or deregistered company (danger), not VAT-registered (info)
- [x] Web server with a JSON API (`POST /api/verifica`)
- [x] Web page: search form, result cards, info sections, mobile layout
- [ ] Batch check from a CSV file (respecting the one-request-per-second limit)
- [ ] Local cache (SQLite)
- [ ] Converting EUR invoices to RON at the National Bank (BNR) rate

## How the data flows

Command line:

```
typed CUI ──► local validation ──► POST request to ANAF ──► parsing ──► Firma ──► output
"RO 1439..."   (cui.py)            (anaf.py, transport)     (anaf.py)   (dataclass) (__main__.py)
                   │                        │
                   └─ invalid CUI:          └─ network down / ANAF 5xx:
                      clear message, exit 2    clear message, exit 1
```

Web page:

```
index.html ──fetch POST /api/verifica──► server.py ──► cui.py + anaf.py ──► ANAF
    ▲                                        │
    └──── JSON {firme, negasite, erori} ◄────┘
          → cards built in JavaScript
```

## Project structure

```
verificator/
  cui.py        CUI validation (check digit algorithm)
  anaf.py       ANAF client: request, parsing, errors
  semnale.py    warning signals
  server.py     web server (Flask) and the API used by the page
  __main__.py   command line interface
web/            web page (HTML, CSS, JavaScript in one file)
tests/
  date/         sample ANAF responses (fictional data), see tests/date/README.md
  test_*.py     tests, no network needed
docs/decizii/   technical decisions and the reasoning behind them
```

## Data source

ANAF's public web service for the VAT payer registry, version 9:
`POST https://webservicesp.anaf.ro/api/PlatitorTvaRest/v9/tva`

- no authentication;
- at most 100 CUIs per request and at most one request per second;
- documentation (in Romanian): [ANAF synchronous web services](https://static.anaf.ro/static/10/Anaf/Informatii_R/Servicii_web/servicii_sincron.html).

This project is not affiliated with ANAF.

## Technical decisions

The decision records are written in Romanian.

| | Decision |
|---|---|
| [001](docs/decizii/001-fara-dependente-externe.md) | Python standard library only (`urllib`), no `requests` |
| [002](docs/decizii/002-transport-injectabil.md) | The HTTP transport is a parameter, so tests run without a network |
| [003](docs/decizii/003-documentatie-vs-realitate.md) | Accept both the documented response format and the one ANAF actually sends |
| [004](docs/decizii/004-validare-cui-locala.md) | Validate the CUI locally, before calling ANAF |
| [005](docs/decizii/005-e-factura-nu-e-semnal.md) | The e-Factura registry field is not a warning signal |
| [006](docs/decizii/006-flask-pentru-pagina-web.md) | Flask for the web server |