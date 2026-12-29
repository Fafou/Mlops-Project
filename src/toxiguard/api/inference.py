"""Chargement du modèle et inférence.

Source du modèle :
- variable MODEL_URI définie (ex. models:/toxiguard@production) -> MLflow Model Registry ;
- sinon -> fichier models/baseline.joblib (versionné avec DVC).
Si aucun modèle ne se charge, l'API démarre quand même et répond 503.
"""

import json
import os

import joblib
import numpy as np

from toxiguard.config import MODELS_DIR, ROOT_DIR

METRICS_FILE = ROOT_DIR / "reports" / "metrics.json"


class ToxicityModel:
    def __init__(self) -> None:
        self.pipeline = None
        self.version = "aucun"
        self.source = "aucun"
        self.load()

    def load(self) -> None:
        uri = os.getenv("MODEL_URI")
        try:
            if uri:
                import mlflow.sklearn

                self.pipeline = mlflow.sklearn.load_model(uri)
                self.version, self.source = uri, "mlflow-registry"
            else:
                path = MODELS_DIR / "baseline.joblib"
                self.pipeline = joblib.load(path)
                self.version, self.source = path.name, "dvc"
        except Exception as error:  # modèle absent ou illisible : l'API renverra 503
            print(f"Modèle non chargé : {error}")
            self.pipeline = None

    @property
    def loaded(self) -> bool:
        return self.pipeline is not None

    def predict_proba(self, texts: list[str]) -> np.ndarray:
        return np.asarray(self.pipeline.predict_proba(texts))

    def explain(self, text: str) -> list[tuple[str, float]]:
        """Poids de chaque mot pour l'étiquette "toxic" : valeur TF-IDF x coefficient de la régression."""
        vectorizer, classifier = self.pipeline[0], self.pipeline[-1]
        coef = classifier.estimators_[0].coef_[0]
        row = vectorizer.transform([text])
        vocabulary = vectorizer.vocabulary_
        words = []
        for word in text.split():
            index = vocabulary.get(word)
            weight = float(row[0, index] * coef[index]) if index is not None else 0.0
            words.append((word, round(weight, 4)))
        return words

    def params(self) -> dict[str, str]:
        if not self.loaded or not hasattr(self.pipeline, "get_params"):
            return {}
        all_params = self.pipeline.get_params()
        keys = [
            "tfidf__max_features",
            "tfidf__ngram_range",
            "clf__estimator__C",
            "clf__estimator__class_weight",
        ]
        return {key: str(all_params[key]) for key in keys if key in all_params}

    @staticmethod
    def metrics() -> dict[str, float]:
        if METRICS_FILE.exists():
            return json.loads(METRICS_FILE.read_text())
        return {}
