import json

text1 = '{"denumire": "CAFENEAUA EXEMPLU SRL", "cui": 12345674, "platitor_tva": true}'

text2 = '''
{
  "date_generale": {"cui": 12345674, "denumire": "CAFENEAUA EXEMPLU SRL"},
  "stare_inactiv": {"statusInactivi": false, "dataInactivare": ""}
}
'''

text3 = '''
{
  "found": [
    {"date_generale": {"cui": 12345674, "denumire": "CAFENEAUA EXEMPLU SRL"},
     "stare_inactiv": {"statusInactivi": false, "dataInactivare": ""}},
    {"date_generale": {"cui": 76543210, "denumire": "FIRMA VECHE EXEMPLU SRL"},
     "stare_inactiv": {"statusInactivi": true, "dataInactivare": "2025-06-10"}},
    {"date_generale": {"cui": 24681350, "denumire": "LIBRARIA EXEMPLU SRL"},
     "stare_inactiv": {"statusInactivi": false, "dataInactivare": ""}}
  ],
  "notFound": [11111110]
}
'''

data1 = json.loads(text1)
denumire=data1["denumire"]
cui=data1["cui"]
platitor_tva=data1["platitor_tva"]

print(f"Denumire: {denumire}, CUI: {cui}, Platitor TVA: {platitor_tva}")

data2 = json.loads(text2)
date_generale = data2["date_generale"]
stare_inactiv = data2["stare_inactiv"]
denumire2 = date_generale["denumire"]
cui2 = date_generale["cui"]
status_inactiv = stare_inactiv["statusInactivi"]
if status_inactiv:
    print(f"{denumire2} este inactivă.")
else:
    print(f"{denumire2} este activă.")

nrI=0
nrA=0
data3 = json.loads(text3)

for firma in data3["found"]:
    date_generale = firma["date_generale"]
    stare_inactiv = firma["stare_inactiv"]
    denumire3 = date_generale["denumire"]
    status_inactiv = stare_inactiv["statusInactivi"]
    cui = date_generale["cui"]
    if status_inactiv:
        data_inactivare = stare_inactiv["dataInactivare"]
        nrI += 1
        print(f"{denumire3} {cui} -inactivă din {data_inactivare}.")
    else:
        nrA += 1
        print(f"{denumire3} {cui}")
if data3["notFound"]:
    print(f"Negasit la ANAF {data3['notFound']}")
print(f"Total firme active: {nrA}, Total firme inactive: {nrI}")

text4 = '''
{
  "found": [
    {"date_generale": {"cui": 12345674, "denumire": "CAFENEAUA EXEMPLU SRL"}},
    {"date_generale": {"cui": 76543210, "denumire": "FIRMA VECHE EXEMPLU SRL"},
     "stare_inactiv": {"statusInactivi": true, "dataInactivare": "2025-06-10"}}
  ],
  "notFound": []
}
'''

text5 = '<html>Serviciu indisponibil</html>'

data4 = json.loads(text4)
for firma in data4["found"]:
    date_generale = firma["date_generale"]
    denumire4 = date_generale["denumire"]
    cui4 = date_generale["cui"]
    stare_inactiv = firma.get("stare_inactiv", {})
    status_inactiv = stare_inactiv.get("statusInactivi", False)
    if status_inactiv:
        data_inactivare = stare_inactiv.get("dataInactivare", "")
        print(f"{denumire4} {cui4} -inactivă din {data_inactivare}.")
    else:
        print(f"{denumire4} {cui4}")

try: 

    data5 = json.loads(text5)
except json.JSONDecodeError as e:
    print(f"Eroare la parsarea JSON: {e}")

