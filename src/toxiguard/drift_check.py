"""PSI, KS, Chi2, export OpenMetrics et reentrainement automatique."""

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency, ks_2samp

from toxiguard.config import ROOT_DIR
from toxiguard.flows import pipeline
from toxiguard.monitoring import current, features, reference


def psi(ref, cur):
    edges = np.unique(np.quantile(ref, np.linspace(0, 1, 11)))
    edges[0], edges[-1] = -np.inf, np.inf
    r = np.clip(np.histogram(ref, edges)[0] / len(ref), 1e-6, None)
    c = np.clip(np.histogram(cur, edges)[0] / len(cur), 1e-6, None)
    return float(np.sum((c - r) * np.log(c / r)))


ref, cur = features(reference), features(current)
lines = ["# TYPE toxiguard_psi gauge"]
drifted = 0
for col in ref.columns:
    value = psi(ref[col], cur[col])
    drifted += value >= 0.2
    lines.append(f'toxiguard_psi{{feature="{col}"}} {value:.4f}')
    print(col, "PSI =", round(value, 3), "| KS p =", ks_2samp(ref[col], cur[col]).pvalue)

# Chi2 sur une variable categorielle : presence d'un point d'exclamation
table = pd.crosstab(
    ["ref"] * len(reference) + ["cur"] * len(current),
    pd.concat([reference, current]).comment_text.str.contains("!").to_numpy(),
)
print("Chi2 p =", chi2_contingency(table)[1])

share = drifted / len(ref.columns)
lines += ["# TYPE toxiguard_drift_share gauge", f"toxiguard_drift_share {share:.4f}", "# EOF"]
(ROOT_DIR / "reports" / "metrics.prom").write_text("\n".join(lines) + "\n")

if share >= 0.30:
    print("ALERTE derive : reentrainement automatique")
    pipeline()