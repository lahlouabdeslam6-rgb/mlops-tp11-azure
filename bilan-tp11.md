# Bilan du TP11 — MLOps dans le cloud Azure

## Partie commune

| Mesure locale | Valeur |
|---|---:|
| Transactions régénérées du TP02 | 5 000 |
| Transactions étiquetées comme fraude | 568 |
| F1 du modèle v1 | 0,8636 |
| Probabilité de fraude de Mme Benali en local | 0,8899 |
| Fichiers de ressources validés hors ligne par le SDK Azure ML | 8 / 8 |
| Estimation du coût de calcul avec les hypothèses du TP | 1,36 USD |

Le modèle v1 a été exporté au format MLflow avec `predict_proba` et la sérialisation `skops`. Les essais de validation négatifs ont bien rejeté le champ `min_instance` et la valeur `deux` pour `instance_count`.

## Parcours Azure for Students

Le workspace `mlw-tp` et le cluster CPU ont été créés dans la région Germany West Central, autorisée par la stratégie de l’abonnement étudiant. Le quota dédié Azure ML relevé est de 6 vCPU pour la famille DSv2 et de 16 vCPU pour Fsv2.

À l’étape A3, deux soumissions utilisant l’environnement du workspace ont renvoyé HTTP 503 (`ContainerRegistryNotAvailable`). Les deux jobs relancés avec l’image Python publique ont abouti. Les journaux Azure confirment les mesures suivantes. Les deux sorties MLflow ont été enregistrées dans Azure sous le nom `detection-fraude`.

| Job Azure | Version enregistrée | F1 | Score Mme Benali |
|---|---:|---:|---:|
| `eager_garden_lvck7zwk4n` | 1 | 0,8636 | 0,8899 |
| `busy_quill_fgv50dqdhk` | 2 | 0,8594 | 0,8917 |

Les YAML effectivement soumis à Azure se trouvent dans `azure/essai-cloud/`. Les déploiements demandent chacun une instance `Standard_F2s_v2`, afin de tenir dans le quota Fsv2 disponible pour les deux versions.

Cost Management affichait 0,1638 USD avant la fin de la séance. Ce relevé intermédiaire est distinct de l’estimation du scénario de l’énoncé (1,36 USD).

À l’étape A7, le point de terminaison Azure a été créé. Les deux déploiements ont ensuite atteint l’état `Failed`. La commande de lecture des journaux a répondu `There are no logs for this deployment at the moment.` Les essais de prédiction et de routage ont été réalisés en suivant le parcours B ci-dessous.

## Test local du déploiement bleu/vert

| Essai sur le même point de terminaison local | Résultat |
|---|---|
| Version bleue v1, 20 requêtes | 20 réponses HTTP 200, probabilité 0,8899, médiane 48 ms |
| Version verte v2, appel forcé | HTTP 200, probabilité 0,8917 |
| Répartition configurée à 90/10, 200 requêtes | 171 bleues, 29 vertes, toutes HTTP 200, médiane 49 ms |
| Retour à 100/0, 20 requêtes | 20 bleues, 0 verte, toutes HTTP 200 |
| Arrêt | Les deux serveurs de score et le routeur ont été arrêtés |

L’essai à 90/10 correspond à une répartition probabiliste. Les 29 appels verts représentent 14,5 % de cet échantillon.

## Suppression des ressources Azure

La suppression du point de terminaison a été vérifiée. La suppression du groupe rg-tp-mlops était encore en cours au dernier contrôle.
