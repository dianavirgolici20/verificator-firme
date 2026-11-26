"""Testeaza transportul HTTP real (urllib) cu un server local in loc de ANAF."""

import json
import socket
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

from verificator.anaf import AnafIndisponibil, ClientAnaf, transport_urllib

RASPUNS = (Path(__file__).parent / "date" / "anaf_raspuns_real.json").read_bytes()


class ServerAnafFals(BaseHTTPRequestHandler):
    primite = []

    def do_POST(self):
        lungime = int(self.headers["Content-Length"])
        ServerAnafFals.primite.append({
            "corp": json.loads(self.rfile.read(lungime)),
            "content_type": self.headers["Content-Type"],
        })
        status, corp = (404, b'{"found": [], "notFound": [24681350]}') if self.path == "/negasit" else (200, RASPUNS)
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(corp)

    def log_message(self, *args):   # fara zgomot in output-ul testelor
        pass


@pytest.fixture
def server():
    ServerAnafFals.primite = []
    srv = HTTPServer(("127.0.0.1", 0), ServerAnafFals)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_port}"
    srv.shutdown()


def test_post_json_si_parsare_pe_http_real(server):
    client = ClientAnaf(transport_urllib, url=server + "/tva")
    firma = client.firma("RO12345674")
    assert firma.denumire == "EXEMPLU SOFTWARE SRL"
    assert ServerAnafFals.primite[0]["content_type"] == "application/json"
    assert ServerAnafFals.primite[0]["corp"][0]["cui"] == 12345674


def test_404_http_real_inseamna_negasita(server):
    client = ClientAnaf(transport_urllib, url=server + "/negasit")
    assert client.firma(24681350) is None


def test_port_inchis_inseamna_anaf_indisponibil():
    with socket.socket() as s:               # gasim un port liber, apoi il lasam inchis
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    client = ClientAnaf(transport_urllib, url=f"http://127.0.0.1:{port}/tva", timeout=2)
    with pytest.raises(AnafIndisponibil):
        client.firma(12345674)
