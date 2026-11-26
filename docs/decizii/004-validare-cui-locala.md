# 004. Validăm CUI-ul local, înainte de apelul la ANAF

**Context.** CUI-ul are o cifră de control (ultima cifră), calculată după un algoritm public.
Majoritatea greșelilor de tastare (o cifră greșită, două cifre inversate) schimbă rezultatul.

**Decizie.** `cui.valideaza()` rulează înainte de orice cerere. Un CUI invalid oprește
cererea cu un mesaj care spune și ce cifră de control era de așteptat.

**De ce.**
- Utilizatorul află imediat că a greșit, fără să aștepte după rețea.
- Nu consumăm din limita de o cerere pe secundă a ANAF pe date care sigur sunt greșite.
- La verificarea în lot (pasul următor), un singur CUI greșit nu trebuie să blocheze tot lotul.
  Vom colecta erorile separat.

**Compromis.** La interogarea unei liste, primul CUI invalid oprește acum toată cererea.
E suficient pentru linia de comandă, dar trebuie schimbat la verificarea în lot.
