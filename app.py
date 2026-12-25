"""Alcoolyte : estimation du taux d'alcoolémie (formule de Widmark).

Aucune dépendance externe : uniquement la bibliothèque standard Python.
Résultat indicatif uniquement, ne jamais s'en servir pour décider de conduire.
"""

import json
import os
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

DENSITE_ETHANOL = 0.8      # g/mL
ELIMINATION = 0.15         # g/L par heure
COEF_K = {"homme": 0.7, "femme": 0.6}

INDEX = (Path(__file__).parent / "index.html").read_bytes()


def calculer_taux(poids, sexe, verres, maintenant=None):
    """Retourne le taux estimé en g/L.

    verres : liste de dicts {"volume_ml", "degre", "heure" (HH:MM)}.
    Chaque verre est éliminé à partir de l'heure où il a été bu.
    """
    if poids <= 0:
        raise ValueError("Le poids doit être positif")
    k = COEF_K.get(sexe)
    if k is None:
        raise ValueError("Sexe attendu : 'homme' ou 'femme'")

    maintenant = maintenant or datetime.now()
    verres = sorted(verres, key=lambda v: v["heure"])
    if not verres:
        return 0.0

    def heures_depuis(hhmm):
        h, m = map(int, hhmm.split(":"))
        debut = maintenant.replace(hour=h, minute=m, second=0, microsecond=0)
        delta = (maintenant - debut).total_seconds() / 3600
        return delta if delta >= 0 else delta + 24  # verre bu avant minuit

    alcool_g = sum(float(v["volume_ml"]) * float(v["degre"]) / 100 * DENSITE_ETHANOL
                   for v in verres)
    duree = heures_depuis(verres[0]["heure"])
    taux = alcool_g / (poids * k) - ELIMINATION * duree
    return round(max(taux, 0.0), 2)


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._send(200, INDEX, "text/html; charset=utf-8")
        elif self.path in ("/static/brocco_foyer.jpg", "/static/brocco_chase.jpg"):
            img_path = Path(__file__).parent / self.path.lstrip("/")
            if img_path.is_file():
                self._send(200, img_path.read_bytes(), "image/jpeg")
            else:
                self._send(404, b"Not found", "text/plain")
        else:
            self._send(404, b"Not found", "text/plain")

    def do_POST(self):
        if self.path != "/api/taux":
            return self._send(404, b"Not found", "text/plain")
        try:
            data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            # L'heure locale vient du client : le conteneur est souvent en UTC.
            maintenant = (datetime.fromisoformat(data["maintenant"])
                          if data.get("maintenant") else None)
            taux = calculer_taux(float(data["poids"]), data["sexe"], data["verres"],
                                 maintenant)
            heures_sobre = round(taux / ELIMINATION, 1)
            body = {"taux": taux, "heures_avant_zero": heures_sobre}
            self._send(200, json.dumps(body).encode(), "application/json")
        except (KeyError, ValueError, TypeError, json.JSONDecodeError) as e:
            self._send(400, json.dumps({"erreur": str(e)}).encode(), "application/json")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    print(f"Alcoolyte sur http://0.0.0.0:{port}")
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()
