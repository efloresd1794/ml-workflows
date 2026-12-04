"""Processing container: fit a least-squares linear model.

Reads every CSV under /opt/ml/processing/input. The column named 'target' is the label,
every other column is a feature. Writes model.json and metrics.json to the output folder.
"""

import csv
import glob
import json
import os

import numpy as np

INPUT_DIR = os.environ.get("INPUT_DIR", "/opt/ml/processing/input")
OUTPUT_DIR = os.environ.get("OUTPUT_DIR", "/opt/ml/processing/output")
TARGET = "target"


def load_rows(input_dir: str) -> list[dict]:
    rows: list[dict] = []
    for path in sorted(glob.glob(os.path.join(input_dir, "*.csv"))):
        with open(path, newline="") as handle:
            # Skip rows with blank cells, the same cleaning the pipeline's preprocess step does.
            rows.extend(row for row in csv.DictReader(handle) if all(value not in ("", None) for value in row.values()))
    if not rows:
        raise ValueError(f"no CSV rows found under {input_dir}")
    return rows


def to_matrix(rows: list[dict]):
    features = [name for name in rows[0] if name != TARGET]
    x = np.array([[float(row[name]) for name in features] for row in rows])
    y = np.array([float(row[TARGET]) for row in rows])
    return features, x, y


def fit(x: np.ndarray, y: np.ndarray):
    design = np.hstack([np.ones((x.shape[0], 1)), x])
    coef, *_ = np.linalg.lstsq(design, y, rcond=None)
    return float(coef[0]), coef[1:]


def rmse(y: np.ndarray, prediction: np.ndarray) -> float:
    return float(np.sqrt(np.mean((y - prediction) ** 2)))


def main() -> None:
    rows = load_rows(INPUT_DIR)
    features, x, y = to_matrix(rows)
    intercept, weights = fit(x, y)

    model = {"intercept": intercept, "weights": dict(zip(features, map(float, weights)))}
    metrics = {"rmse": rmse(y, intercept + x @ weights), "rows": len(rows)}

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(os.path.join(OUTPUT_DIR, "model.json"), "w") as handle:
        json.dump(model, handle, indent=2)
    with open(os.path.join(OUTPUT_DIR, "metrics.json"), "w") as handle:
        json.dump(metrics, handle, indent=2)
    print(json.dumps(metrics))


if __name__ == "__main__":
    main()
