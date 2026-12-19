"""Entraîne et enregistre la forêt de détection de fraude du TP11."""
import argparse

import mlflow
import mlflow.sklearn
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", required=True)
    parser.add_argument("--n_estimators", type=int, default=300)
    parser.add_argument("--max_depth", type=int, default=12)
    output = parser.add_mutually_exclusive_group(required=True)
    output.add_argument("--sortie_modele")
    output.add_argument("--nom_registre")
    args = parser.parse_args()

    transactions = pd.read_csv(args.data)
    features = transactions.drop(columns="fraude")
    target = transactions["fraude"]
    train_x, test_x, train_y, test_y = train_test_split(
        features, target, test_size=0.25, random_state=42
    )
    model = RandomForestClassifier(
        n_estimators=args.n_estimators, max_depth=args.max_depth, random_state=42
    ).fit(train_x, train_y)
    predictions = model.predict(test_x)
    benali = pd.DataFrame(
        [{"montant": 1800.0, "anciennete": 30, "freq_24h": 4, "nuit": 1}]
    )
    metrics = {
        "f1": f1_score(test_y, predictions),
        "precision": precision_score(test_y, predictions),
        "recall": recall_score(test_y, predictions),
        "proba_benali": float(model.predict_proba(benali)[0, 1]),
    }
    options = {
        "input_example": test_x.iloc[:3],
        "pyfunc_predict_fn": "predict_proba",
        "serialization_format": "skops",
        "skops_trusted_types": ["sklearn.tree._tree.Tree"],
    }
    with mlflow.start_run():
        mlflow.log_params({"n_estimators": args.n_estimators, "max_depth": args.max_depth})
        mlflow.log_metrics(metrics)
        if args.sortie_modele:
            mlflow.sklearn.save_model(model, args.sortie_modele, **options)
        else:
            mlflow.sklearn.log_model(
                model, name="model", registered_model_name=args.nom_registre, **options
            )
    print(f"F1 = {metrics['f1']:.4f} | proba Mme Benali = {metrics['proba_benali']:.4f}")


if __name__ == "__main__":
    main()
