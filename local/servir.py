"""Expose une version du registre MLflow sur le port local indiqué."""
import argparse

import mlflow.pyfunc
import pandas as pd
import uvicorn
from fastapi import FastAPI, HTTPException


def create_app(version):
    model = mlflow.pyfunc.load_model(f"models:/detection-fraude/{version}")
    app = FastAPI(title=f"detection-fraude v{version}")

    @app.get("/health")
    def health():
        return {"statut": "ok", "version_modele": str(version)}

    @app.post("/score")
    def score(body: dict):
        try:
            data = body["input_data"]
            features = pd.DataFrame(data["data"], columns=data["columns"])
            return model.predict(features).tolist()
        except (KeyError, TypeError, ValueError, mlflow.exceptions.MlflowException) as error:
            raise HTTPException(status_code=422, detail=str(error)) from error

    return app


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", type=int)
    parser.add_argument("port", type=int)
    args = parser.parse_args()
    uvicorn.run(create_app(args.version), host="127.0.0.1", port=args.port)
