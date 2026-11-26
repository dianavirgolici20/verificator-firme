# 005. Câmpul e-Factura nu este un semnal de atenție

**Context.** Inițial am vrut ca aplicația să afișeze un avertisment când o firmă nu apare
în e-Factura (câmpul `statusRO_e_Factura` din răspunsul ANAF). Presupunerea era că o firmă
care nu folosește e-Factura e suspectă, pentru că facturile între firme trec obligatoriu
prin acest sistem.

Când am rulat aplicația pe o firmă reală, mare, activă și plătitoare de TVA, câmpul a fost
`false`. Rezultatul nu avea sens, așa că am investigat ce înseamnă de fapt câmpul.

**Decizie.** Câmpul `statusRO_e_Factura` nu devine semnal de atenție. Aplicația îl
afișează doar ca informație, fără culoare de avertisment.

**De ce.** Câmpul nu arată dacă firma folosește sistemul RO e-Factura, ci dacă e înscrisă
în **Registrul** RO e-Factura. Din 1 ianuarie 2024, sistemul e obligatoriu pentru toate
firmele, iar înscrierea în registru nu mai e necesară. A rămas doar opțională, pentru
anumite categorii. Așadar, `false` e situația normală pentru majoritatea firmelor.

Dacă păstram regula inițială, aproape toate firmele ar fi primit un avertisment.
Utilizatorii ar fi învățat să ignore avertismentele, inclusiv pe cele importante, cum e
cel pentru o firmă inactivă.

**Compromis.** Aplicația nu poate spune dacă o firmă trimite efectiv facturi prin
e-Factura, pentru că ANAF nu oferă public această informație. E mai bine să nu afișăm
nimic despre asta decât să afișăm ceva greșit.

**Lecția.** Numele unui câmp nu garantează ce înseamnă. Am verificat pe date reale înainte
să construim o regulă pe el.