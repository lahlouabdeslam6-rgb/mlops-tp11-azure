"""Envoie le dossier de Mme Benali au point de terminaison et mesure la réponse."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
from statistics import median
from time import perf_counter

import requests


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("--cle", default=os.environ.get("TP11_ENDPOINT_KEY"))
    parser.add_argument("--n", type=int, default=1)
    parser.add_argument("--deploiement", choices=("bleu", "vert"))
    parser.add_argument("--montant", type=float, default=1800.0)
    args = parser.parse_args()
    if args.n < 1:
        parser.error("--n doit être positif.")

    headers = {}
    if args.cle:
        headers["Authorization"] = f"Bearer {args.cle}"
    if args.deploiement:
        headers["azureml-model-deployment"] = args.deploiement
    payload = json.loads(Path(__file__).with_name("requete.json").read_text(encoding="utf-8"))
    payload["input_data"]["data"][0][0] = args.montant
    counts, scores, durations = Counter(), Counter(), []
    with requests.Session() as session:
        for _ in range(args.n):
            start = perf_counter()
            response = session.post(args.url, json=payload, headers=headers, timeout=30)
            durations.append((perf_counter() - start) * 1000)
            counts[(response.status_code, response.headers.get("azureml-model-deployment", "?"))] += 1
            if response.ok:
                scores[f"{response.json()[0][1]:.4f}"] += 1
    print("reponses (code, deploiement) :", dict(sorted(counts.items())))
    if scores:
        print("reponses par probabilite :", dict(sorted(scores.items())))
    if response.ok:
        print(f"probabilite de fraude de Mme Benali : {response.json()[0][1]:.4f}")
    else:
        print("derniere reponse :", response.status_code, response.text[:200])
    print(f"latence vue du client : mediane {median(durations):.0f} ms sur {args.n} appel(s)")
    return int(any(code >= 400 for code, _ in counts))


if __name__ == "__main__":
    raise SystemExit(main())
