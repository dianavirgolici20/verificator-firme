# 002. Transportul HTTP e un parametru

**Context.** Vrem să testăm parsarea răspunsurilor ANAF și tratarea erorilor (404, 503,
rețea căzută) fără să depindem de rețea și fără să încărcăm serviciul ANAF, care permite
o singură cerere pe secundă.

**Decizie.** `ClientAnaf` primește o funcție `transport(url, corp, timeout) -> (status, corp)`.
În aplicație e `transport_urllib`; în teste e un transport fals, care întoarce răspunsuri
salvate în `tests/date/`.

**De ce.**
- Testele rulează în aproximativ o secundă, fără internet și fără să fie afectate de
  starea serviciului ANAF.
- Putem simula ușor cazuri greu de obținut pe serviciul real: 503, timeout, JSON stricat.
- Transportul real e testat separat, cu un mic server HTTP local (`tests/test_transport.py`).

**Compromis.** Dacă ANAF își schimbă formatul, testele cu răspunsuri salvate nu vor
observa. Soluția: din când în când, salvăm un răspuns real nou în `tests/date/`.
