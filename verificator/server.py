"""Serverul web: pagina + API-ul pe care îl folosește pagina.

Pornire:  python -m verificator.server
Apoi deschizi în browser:  http://127.0.0.1:5000
"""

from __future__ import annotations

from dataclasses import asdict
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

from .anaf import MAXIM_CUI_PE_CERERE, AnafIndisponibil, ClientAnaf, EroareAnaf, Firma
from .cui import CuiInvalid, valideaza
from .semnale import semnale

FOLDER_WEB = Path(__file__).resolve().parent.parent / "web"


def firma_ca_dict(firma: Firma) -> dict:
    date = asdict(firma)
    date["semnale"] = [asdict(s) for s in semnale(firma)]
    return date


def create_app(client: ClientAnaf | None = None) -> Flask:
    app = Flask(__name__)
    app.json.ensure_ascii = False
    app.json.mimetype = "application/json; charset=utf-8" 
    client = client or ClientAnaf()

    @app.get("/")
    def pagina():
        return send_from_directory(FOLDER_WEB, "index.html")

    @app.get("/<path:fisier>")
    def fisiere_web(fisier):
        return send_from_directory(FOLDER_WEB, fisier)

    @app.post("/api/verifica")
    def verifica():
        cerere = request.get_json(silent=True)
        if not isinstance(cerere, dict) or not isinstance(cerere.get("cuiuri"), list):
            return jsonify(eroare='Trimite un JSON de forma {"cuiuri": ["RO14399840"]}.'), 400

        valide, erori = [], []
        for text in cerere["cuiuri"]:
            text = str(text).strip()
            if not text:
                continue
            try:
                valide.append(valideaza(text))
            except CuiInvalid as e:
                erori.append({"cui": text, "mesaj": str(e)})

        if not valide and not erori:
            return jsonify(eroare="Nu ai trimis niciun CUI."), 400
        if len(set(valide)) > MAXIM_CUI_PE_CERERE:
            return jsonify(eroare=f"Poți verifica cel mult {MAXIM_CUI_PE_CERERE} de firme odată."), 400

        firme, negasite = [], []
        if valide:
            try:
                rezultat = client.interogheaza(valide)
            except AnafIndisponibil as e:
                app.logger.warning("ANAF indisponibil: %s", e)
                return jsonify(eroare="ANAF nu răspunde acum. Încearcă din nou peste câteva minute."), 503
            except EroareAnaf as e:
                app.logger.error("Răspuns neașteptat de la ANAF: %s", e)
                return jsonify(eroare="ANAF a trimis un răspuns neașteptat. Încearcă din nou mai târziu."), 502
            firme = [firma_ca_dict(f) for f in rezultat.gasite]
            negasite = rezultat.negasite

        return jsonify(firme=firme, negasite=negasite, erori=erori)

    return app


if __name__ == "__main__":
    create_app().run(debug=True)
