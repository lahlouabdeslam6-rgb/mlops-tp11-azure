"""Vérifie les huit ressources avec le SDK Azure ML, sans connexion."""
import logging
from pathlib import Path

from azure.ai.ml import (
    load_compute, load_data, load_environment, load_job,
    load_online_deployment, load_online_endpoint,
)

FILES = {
    "compute.yml": load_compute,
    "data.yml": load_data,
    "env.yml": load_environment,
    "job.yml": load_job,
    "job-v2.yml": load_job,
    "endpoint.yml": load_online_endpoint,
    "deploy-bleu.yml": load_online_deployment,
    "deploy-vert.yml": load_online_deployment,
}


def main():
    logging.disable(logging.WARNING)
    azure = Path(__file__).resolve().parent / "azure"
    failures = 0
    for filename, load in FILES.items():
        try:
            load(source=azure / filename)
        except Exception as error:
            print(f"{filename:16} ERREUR  {error}")
            failures += 1
        else:
            print(f"{filename:16} OK")
    print(f"{len(FILES) - failures}/{len(FILES)} fichiers valides selon le SDK Azure ML")
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
