# 003. Documentația ANAF și răspunsurile reale diferă

**Context.** Documentația oficială ANAF și răspunsurile reale ale serviciului v9 nu se
potrivesc complet:

| | Documentația | Răspunsul real |
|---|---|---|
| Înveliș | `{"cod": 200, "message": "SUCCESS", "found": [...]}` | începe direct cu `found` și `notFound` |
| `perioade_TVA` | obiect | listă |
| Stări (`scpTVA`, `statusInactivi`...) | text `"true"` / `"false"` | booleene |
| Date lipsă | nespecificat | șiruri goale |

În plus, exemplul JSON din documentație are erori de sintaxă (acolade și ghilimele lipsă).

**Decizie.** Parsarea acceptă ambele forme. Un test (`test_formatul_din_documentatie_da_acelasi_rezultat`)
verifică faptul că ambele produc exact aceeași `Firma`.

**De ce.** Dacă ne-am baza doar pe documentație, aplicația ar cădea pe răspunsurile reale.
Dacă ne-am baza doar pe răspunsurile reale, ar cădea în ziua în care ANAF aliniază serviciul
la documentație.

**Compromis.** Puțin cod în plus (funcția `_bool` acceptă și text), dar izolat într-un singur loc.
