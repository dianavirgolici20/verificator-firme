# Răspunsuri ANAF pentru teste

**Datele sunt fictive** (denumiri, adrese, CUI-uri generate cu o cifră de control validă).
Structura urmează documentația oficială ANAF și comportamentul real al serviciului v9:

- `anaf_raspuns_real.json`: formatul real (fără învelișul `cod`/`message`, `perioade_TVA` ca listă,
  stări booleene); o firmă activă plătitoare de TVA, una inactivă și un CUI negăsit.
- `anaf_raspuns_documentatie.json`: formatul din documentație (înveliș `cod`/`message`,
  `perioade_TVA` ca obiect, stări ca text `"true"`/`"false"`).
- `anaf_raspuns_404.json`: niciun CUI găsit.

Când rulezi aplicația pe rețea, poți înlocui aceste fișiere cu răspunsuri reale salvate,
ca testele să verifice exact ce trimite ANAF azi.
