"""Compare 3 modeles dans MLflow, avec courbe ROC et matrices de confusion."""

import matplotlib.pyplot as plt
import mlflow
import mlflow.sklearn
from sklearn.linear_model import LogisticRegression, SGDClassifier
from sklearn.metrics import (RocCurveDisplay, confusion_matrix, f1_score,
                             recall_score, roc_auc_score)
from sklearn.model_selection import train_test_split
from sklearn.multiclass import OneVsRestClassifier
from sklearn.naive_bayes import ComplementNB

from toxiguard.config import LABELS, RANDOM_STATE
from toxiguard.data.load import load_jigsaw
from toxiguard.models.pipeline import build_pipeline

MODELS = {
    "logreg": LogisticRegression(C=4.0, class_weight="balanced", max_iter=1000),
    "naive_bayes": ComplementNB(),
    "sgd": SGDClassifier(loss="log_loss", class_weight="balanced", random_state=RANDOM_STATE),
}

df = load_jigsaw()
x_train, x_test, y_train, y_test = train_test_split(
    df["clean_text"], df[LABELS], test_size=0.2, random_state=RANDOM_STATE
)
mlflow.set_experiment("toxiguard-baseline")

for name, classifier in MODELS.items():
    with mlflow.start_run(run_name=name):
        model = build_pipeline().set_params(clf=OneVsRestClassifier(classifier))
        model.fit(x_train, y_train)
        proba = model.predict_proba(x_test)
        pred = (proba >= 0.5).astype(int)
        metrics = {
            "roc_auc_macro": roc_auc_score(y_test, proba, average="macro"),
            "f1_macro": f1_score(y_test, pred, average="macro", zero_division=0),
            "recall_macro": recall_score(y_test, pred, average="macro", zero_division=0),
        }
        mlflow.log_param("model", name)
        mlflow.log_metrics(metrics)
        matrices = {
            label: confusion_matrix(y_test[label], pred[:, i]).tolist()
            for i, label in enumerate(LABELS)
        }
        mlflow.log_dict(matrices, "confusion_matrices.json")
        display = RocCurveDisplay.from_predictions(y_test["toxic"], proba[:, 0])
        mlflow.log_figure(display.figure_, "roc_toxic.png")
        plt.close("all")
        mlflow.sklearn.log_model(model, "model")
        print(name, {k: round(v, 3) for k, v in metrics.items()})