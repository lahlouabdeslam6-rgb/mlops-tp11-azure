"""Répartit les appels locaux entre bleu et vert d'après trafic.json."""
import json
import random
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from time import perf_counter

import requests

DEPLOYMENTS = {"bleu": "http://127.0.0.1:5011", "vert": "http://127.0.0.1:5012"}
TRAFFIC = Path(__file__).with_name("trafic.json")
HEADER = "azureml-model-deployment"


class Router(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/score":
            self.send_error(404)
            return
        forced = self.headers.get(HEADER)
        try:
            if forced is None:
                weights = json.loads(TRAFFIC.read_text(encoding="utf-8-sig"))
                deployment = random.choices(
                    list(DEPLOYMENTS), weights=[weights.get(name, 0) for name in DEPLOYMENTS]
                )[0]
            else:
                deployment = forced
            upstream = DEPLOYMENTS[deployment]
            length = int(self.headers["Content-Length"])
        except (KeyError, TypeError, ValueError, OSError) as error:
            self.send_error(400, explain=str(error))
            return
        start = perf_counter()
        try:
            response = requests.post(
                upstream + "/score",
                data=self.rfile.read(length),
                headers={"Content-Type": "application/json"},
                timeout=10,
            )
        except requests.RequestException:
            self.send_error(502)
            return
        elapsed = (perf_counter() - start) * 1000
        print(f"{deployment:4} {response.status_code} {elapsed:6.1f} ms", flush=True)
        self.send_response(response.status_code)
        self.send_header("Content-Type", response.headers.get("Content-Type", "application/json"))
        self.send_header(HEADER, deployment)
        self.end_headers()
        self.wfile.write(response.content)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print("Répartiteur à l'écoute sur 127.0.0.1:5010", flush=True)
    with ThreadingHTTPServer(("127.0.0.1", 5010), Router) as server:
        server.serve_forever()
