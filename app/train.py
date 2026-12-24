"""Train an illustrative deadline risk classifier on simulated examples only."""
from pathlib import Path
import json
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, roc_auc_score, brier_score_loss
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
SEED = 42

def train():
    rng = np.random.default_rng(SEED)
    n = 1800
    days = rng.integers(0, 15, n)
    hours = rng.integers(1, 25, n)
    parallel = rng.integers(0, 13, n)
    features = np.column_stack([days, hours, parallel])
    # The assumed synthetic process represents more work / less time as riskier.
    # This is not a measured model of student behaviour.
    logits = -0.5 - 0.30 * days + 0.15 * hours + 0.18 * parallel
    probability = 1 / (1 + np.exp(-logits))
    labels = rng.binomial(1, probability)
    Xtr, Xte, ytr, yte = train_test_split(features, labels, test_size=0.25,
                                       stratify=labels, random_state=SEED)
    model = LogisticRegression(random_state=SEED).fit(Xtr, ytr)
    prediction = model.predict_proba(Xte)[:, 1]
    result = {
        "version": "synthetic-v1",
        "source": "synthetic simulation only",
        "features": ["days", "hours", "parallel"],
        "intercept": round(float(model.intercept_[0]), 10),
        "coefficients": [round(float(x), 10) for x in model.coef_[0]],
        "metrics": {
            "train_count": len(Xtr), "test_count": len(Xte),
            "accuracy": round(accuracy_score(yte, prediction >= 0.5), 4),
            "majority_accuracy": round(float(max(yte.mean(), 1-yte.mean())), 4),
            "roc_auc": round(roc_auc_score(yte, prediction), 4),
            "brier": round(brier_score_loss(yte, prediction), 4)
        },
        "seed": SEED
    }
    out = ROOT / "handoff/src/risk-weights.js"
    out.write_text("(function(root){const weights=" + json.dumps(result, indent=2) +
                   ";if(typeof module!=='undefined'&&module.exports)module.exports=weights;"
                   "else root.DeadlineRiskWeights=weights;})(typeof window!=='undefined'?window:globalThis);\n",
                   encoding="utf-8")
    (ROOT / "app/metrics.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
if __name__ == "__main__":
    train()
