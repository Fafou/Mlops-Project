# FICHE DE CADRAGE : SYNOPSIS DU PROJET MLOPS (SESSION 2026–2027)

## 1. Informations Générales & Équipe

* **Titre du Projet :** ToxiGuard, plateforme MLOps de détection de commentaires toxiques
* **Taille du groupe :** 4 étudiantes
* **Membres de l'équipe (rôles prévus) :**
  1. Asma Jleili (Data & DVC)
  2. Farah Charfeddine (Modeling & MLflow)
  3. Ranim Khalifa (Serving & CI/CD)
  4. Chaima Ben Radhia (Observabilité)
* **Réalisation :** l'implémentation technique a été réalisée par Farah Charfeddine.
* **Dépôt GitHub :** https://github.com/Fafou/Mlops-Project

## 2. Problématique Métier & Cas d'Usage

* **Contexte :** la modération humaine ne suit pas le volume de commentaires en ligne.
* **Décision assistée :** si un score atteint 50 %, un modérateur vérifie le commentaire.
* **Objectif quantifié (KPI) :** rappel moyen >= 0,80 (actuel : 0,76).

## 3. Formulation Machine Learning & Dataset

* **Type de problème :** classification multi-label (6 étiquettes).
* **Variables cibles (0 ou 1) :** toxic, severe_toxic, obscene, threat, insult, identity_hate.
* **Source :** https://www.kaggle.com/c/jigsaw-toxic-comment-classification-challenge/data
* **Volume :** 159 571 lignes, 8 colonnes.
* **Entrée du modèle :** comment_text (texte). Pas de variables numériques ni catégorielles d'entrée.
* **Variables calculées pour la surveillance :** longueur, nombre de mots, score toxic.
* **Métriques cibles :** ROC-AUC >= 0,95 ; rappel >= 0,80 ; F1 >= 0,65 (actuels : 0,977 ; 0,764 ; 0,592).

## 4. Architecture MLOps

| Composant | Outil et configuration |
|---|---|
| Versioning des données | DVC, remote local, `dvc.yaml` |
| Tracking et Registry | MLflow local et Model Registry |
| API | FastAPI avec Swagger |
| Validation | Schémas Pydantic |
| Packaging | Docker multi-stage non-root et Docker Compose |
| Intégration continue | GitHub Actions : Ruff et Pytest (couverture >= 75 %) |
| Rapports CML | Métriques en commentaire de Pull Request (entraînement local) |
| Orchestration | Prefect 3.x, Work Pool, CRON |
| Déploiement | Blue/Green avec Nginx (démonstration) |
| Dérive | KS, Chi2, PSI, rapport Evidently |
| Métriques | Format OpenMetrics sur `/metrics` |
| Rétroaction | Réentraînement si drift_share >= 0,30 |

## 5. Scénario de Data Drift Simulé

* **Variables qui dérivent :** score toxic (part plus élevée de commentaires toxiques).
* **Injection :** échantillon actuel avec 40 % de commentaires toxiques ; dérive de concept avec 10 % des sains passés en toxiques.
* **Seuil d'alerte :** PSI >= 0,20 sur au moins 30 % des variables.
* **Comportement :** appel du flow Prefect de réentraînement et mise à jour du Model Registry.
* **Limite :** le réentraînement utilise les mêmes données.

## 6. Planning & Validation Enseignant

* [x] Jalon 1 : dépôt, synopsis, dataset sous DVC
* [x] Jalon 2 : DVC, MLflow, tests Pytest
* [x] Jalon 3 : API, Dockerfile, CI
* [x] Jalon 4 : Prefect, dérive, Prometheus
* [x] Jalon final : tag `v1.0-release` et démonstration technique

> **Avis de l'Enseignant :** `[  ] VALIDÉ  /  [  ] À REVOIR`
> **Commentaires :**
