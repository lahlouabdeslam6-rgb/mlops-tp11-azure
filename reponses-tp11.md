# TP11 — Questions de compréhension

1. **Identité de la prédiction.** Le modèle v1 utilise les mêmes transactions générées par le script du TP02, le même découpage de test de 25 % avec la graine 42, les mêmes paramètres de forêt (300 arbres, profondeur maximale 12, graine 42) et la même version de scikit-learn (1.9.1). Le service appelle `predict_proba` sur les mêmes quatre variables dans le même ordre. La valeur locale de référence pour Mme Benali est de 0,8899.

2. **Point de terminaison et déploiement.** Le point de terminaison fournit l’adresse stable et la clé. Un déploiement associe une version du modèle à son environnement et à une capacité de calcul. Dans le parcours local, `routeur.py` fournit l’adresse stable. Les deux instances de `servir.py` chargent chacune leur version.

3. **Sortie nommée.** `save_model` écrit le modèle dans le répertoire donné par `outputs.modele`. Azure peut enregistrer cette sortie avec l’URI du job. Le fichier `MLmodel` décrit les formats MLflow, la fonction de prédiction, les dépendances et le schéma des entrées et sorties. Azure ML peut ainsi servir ce modèle avec le format MLflow.

4. **Contrôle hors ligne.** Le SDK charge les huit YAML et vérifie la structure des objets et les types des champs. Il a détecté le champ erroné `min_instance` et la valeur `deux` pour `instance_count`. Le quota et la politique de régions se contrôlent à l’étape A1. La disponibilité du nom de l’endpoint se vérifie à l’étape A7 lors de sa création.

5. **Bleu et vert.** Chaque appel est routé selon les poids de trafic. Sur 200 appels à 90/10, le vert reçoit environ 20 appels. Le nombre précis varie d’un essai à l’autre. Le retour à 100/0 modifie les poids du routeur ou du point de terminaison. L’adresse et les versions déployées restent disponibles.

6. **Données d’entrée.** Le schéma du modèle attend un montant décimal, comme `1800.0`. Une valeur entière peut échouer au contrôle de type du point de terminaison. `-5.0` respecte le type numérique et le modèle peut produire un score. Une règle métier de montant positif s’ajoute dans la couche de validation de l’API, avant l’inférence.

7. **Coût et quota.** Selon les hypothèses du script `couts.py`, le calcul de la séance coûte 1,36 USD et une instance DS3_v2 laissée un mois représente 198,56 USD. Deux déploiements DS3_v2 demandent 16 vCPU de quota dans le scénario du TP. Chaque déploiement actif de 4 vCPU réserve une instance supplémentaire pour les mises à jour, ce qui porte sa réservation à 8 vCPU.

8. **Local et cloud.** Les ressources Azure, leurs fichiers de déploiement et les URI Azure sont liés au service managé. Les données CSV, l’entraînement Python, le modèle MLflow et le contrat JSON sont réutilisables. Le cloud permet d’exercer l’entraînement managé, le registre et le déploiement. Le parcours local permet de vérifier le même contrat de prédiction et le routage lorsque l’accès au calcul managé est limité.
