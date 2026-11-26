# 001. Fără dependențe externe

**Context.** Pentru cereri HTTP, varianta obișnuită în Python e biblioteca `requests`.
Aplicația face însă un singur tip de cerere: un POST cu JSON.

**Decizie.** Folosim `urllib.request` din biblioteca standard.

**De ce.**
- Aplicația rulează imediat după descărcare, fără `pip install`.
- Codul de rețea are sub 15 rânduri, într-o singură funcție (`transport_urllib`).
- Dacă mai târziu vom avea nevoie de reîncercări automate sau de sesiuni, înlocuim doar
  acea funcție (vezi decizia 002).

**Compromis.** `urllib` tratează erorile 4xx/5xx ca excepții (`HTTPError`), nu ca
răspunsuri. Le prindem explicit și întoarcem statusul și corpul, ca restul codului să
le trateze la fel.
