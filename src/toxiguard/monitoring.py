"""Rapport de derive. Les donnees 'nouvelles' sont SIMULEES pour la demo."""

import joblib
import pandas as pd
from evidently import Report
from evidently.presets import DataDriftPreset
from sklearn.metrics import recall_score

from toxiguard.config import MODELS_DIR, RAW_DIR, ROOT_DIR
from toxiguard.data.preprocess import clean_text

model = joblib.load(MODELS_DIR / "baseline.joblib")
df = pd.read_csv(RAW_DIR / "train.csv")

reference = df.sample(3000, random_state=42)
rest = df.drop(reference.index)
current = pd.concat([
    rest[rest.toxic == 1].sample(1200, random_state=1),
    rest[rest.toxic == 0].sample(1800, random_state=1),
])


def scores(data):
    return model.predict_proba(data.comment_text.map(clean_text))[:, 0]


def features(data):
    return pd.DataFrame({
        "longueur": data.comment_text.str.len().to_numpy(),
        "mots": data.comment_text.str.split().str.len().to_numpy(),
        "score_toxic": scores(data),
    })


report = Report([DataDriftPreset()])
result = report.run(current_data=features(current), reference_data=features(reference))
(ROOT_DIR / "reports").mkdir(exist_ok=True)
result.save_html(str(ROOT_DIR / "reports" / "drift.html"))

# Derive de concept simulee : la regle change, 10 % des sains deviennent toxiques
new_labels = current.toxic.copy()
new_labels.loc[current[current.toxic == 0].sample(frac=0.10, random_state=2).index] = 1
pred = scores(current) >= 0.5
print("Rappel avant :", round(recall_score(current.toxic, pred), 3))
print("Rappel apres :", round(recall_score(new_labels, pred), 3))