# 006. Flask pentru serverul web

**Context.** Aplicația trebuie să aibă o pagină web. Pagina nu poate întreba ANAF direct
din browser: browserele blochează cererile către alte site-uri care nu le permit explicit
(regula CORS), iar serviciile ANAF nu sunt făcute pentru apeluri din browser. E nevoie de un
server al nostru, care primește cererea de la pagină și o trimite mai departe la ANAF.

**Decizie.** Folosim Flask. Serverul are o singură rută de API, `POST /api/verifica`, și
servește fișierele paginii din folderul `web/`. Asta înlocuiește parțial decizia 001
(„fără dependențe externe”): aplicația are acum o dependență, Flask.

**De ce.**
- Flask e cea mai simplă bibliotecă web din Python: serverul întreg are sub 80 de rânduri.
- `cui.py`, `anaf.py` și `semnale.py` rămân neschimbate. Serverul doar le apelează.
- Clientul ANAF e dat serverului din afară (`create_app(client)`), la fel ca transportul
  din decizia 002. Testele serverului rulează fără rețea.
- Aici am rezolvat și compromisul din decizia 004: un CUI invalid nu mai oprește toată
  verificarea. Apare la `erori`, iar celelalte firme sunt verificate normal.

**Compromis.** Cine vrea să ruleze aplicația trebuie să instaleze Flask
(`pip install -r requirements.txt`). Serverul pornit cu `python -m verificator.server`
e unul de dezvoltare, potrivit pentru folosire locală, nu pentru publicare pe internet.

## Contractul dintre pagină și server

Cerere:
```json
{"cuiuri": ["RO14399840", "12345674"]}
```

Răspuns (200):
```json
{
  "firme": [{"cui": 14399840, "denumire": "...", "inactiv": false, "semnale": [...], ...}],
  "negasite": [12345674],
  "erori": [{"cui": "12345675", "mesaj": "Cifra de control nu se potrivește..."}]
}
```

Erori: `400` cerere greșită, `502` răspuns neașteptat de la ANAF, `503` ANAF nu răspunde.
Toate au forma `{"eroare": "mesaj pentru utilizator"}`.
