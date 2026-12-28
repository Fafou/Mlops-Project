\# Synopsis : ToxiGuard

\- Problème : la modération humaine ne suit pas le volume de commentaires.

\- Dataset : Jigsaw Toxic Comment (Kaggle), 159 571 lignes, 8 colonnes.

\- Cibles : toxic, severe\_toxic, obscene, threat, insult, identity\_hate (multi-label).

\- Objectifs : ROC-AUC >= 0,95, rappel >= 0,80, F1 >= 0,65.

\- Architecture : DVC, MLflow, FastAPI, Docker, GitHub Actions + CML, Prefect, Evidently, Prometheus, Blue/Green.

\- Dérive : simulée ; alerte si PSI >= 0,20 sur au moins 30 % des variables.

\- Limite : données textuelles, sans 5 variables numériques d'entrée.

