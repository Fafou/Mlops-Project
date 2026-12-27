"""Pipeline Prefect : entraine, controle la qualite, enregistre le modele."""

import mlflow
from prefect import flow, task

from toxiguard.models.train import main


@task(retries=2, retry_delay_seconds=10)
def train() -> tuple:
    metrics = main(max_features=50_000, c=4.0)
    return metrics, mlflow.last_active_run().info.run_id


@task
def register(run_id: str):
    version = mlflow.register_model(f"runs:/{run_id}/model", "toxiguard")
    client = mlflow.MlflowClient()
    client.set_registered_model_alias("toxiguard", "production", version.version)


@flow(name="toxiguard-pipeline", log_prints=True)
def pipeline(min_roc_auc: float = 0.95):
    metrics, run_id = train()
    if metrics["roc_auc_macro"] >= min_roc_auc:
        register(run_id)
        print("Modele accepte et enregistre")
    else:
        print("Modele refuse : note trop basse")


if __name__ == "__main__":
    pipeline()