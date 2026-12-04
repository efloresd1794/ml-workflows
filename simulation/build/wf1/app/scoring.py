"""Linear scoring: score = intercept + sum(weight[feature] * value[feature])."""

import csv
import io
import json


def load_model(text: str) -> dict:
    model = json.loads(text)
    if "intercept" not in model or "weights" not in model:
        raise ValueError("model must define 'intercept' and 'weights'")
    return model


def score_row(model: dict, row: dict) -> float:
    total = float(model["intercept"])
    for feature, weight in model["weights"].items():
        if feature not in row or row[feature] in ("", None):
            raise KeyError(f"missing feature '{feature}'")
        total += float(weight) * float(row[feature])
    return total


def score_csv(model: dict, text: str) -> list[dict]:
    reader = csv.DictReader(io.StringIO(text))
    return [
        {"row": index, "score": round(score_row(model, row), 6)}
        for index, row in enumerate(reader)
    ]
