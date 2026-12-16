"""Validation and prediction (same logic as ml/predict.py), loaded once at startup."""
import joblib
import pandas as pd

from .config import MODEL_PATH

FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]
LABELS = {"N": "Nitrogen (N)", "P": "Phosphorus (P)", "K": "Potassium (K)", "temperature": "Temperature",
          "humidity": "Humidity", "ph": "Soil pH", "rainfall": "Rainfall"}
RANGES = {
    "N": (0, 200), "P": (0, 200), "K": (0, 250),
    "temperature": (0, 50), "humidity": (0, 100), "ph": (0, 14), "rainfall": (0, 400),
}

_model = None


def get_model():
    global _model
    if _model is None:
        if not MODEL_PATH.exists():
            raise RuntimeError("ml/model.joblib not found. Run: python ml/train.py")
        _model = joblib.load(MODEL_PATH)
    return _model


def validate(values: dict):
    """Returns (clean_values, errors). Missing, non-numeric and out-of-range values give messages (FR-4)."""
    errors, clean = [], {}
    for name in FEATURES:
        raw = values.get(name)
        if raw is None or (isinstance(raw, str) and raw.strip() == ""):
            errors.append(f"{LABELS[name]} is missing.")
            continue
        try:
            number = float(raw)
        except (TypeError, ValueError):
            errors.append(f"{LABELS[name]} must be a number.")
            continue
        if number != number or number in (float("inf"), float("-inf")):
            errors.append(f"{LABELS[name]} must be a number.")
            continue
        low, high = RANGES[name]
        if not (low <= number <= high):
            errors.append(f"{LABELS[name]} must be between {low} and {high}.")
            continue
        clean[name] = number
    return clean, errors


def predict_top3(clean: dict):
    model = get_model()
    row = pd.DataFrame([[clean[n] for n in FEATURES]], columns=FEATURES)
    probabilities = model.predict_proba(row)[0]
    top = probabilities.argsort()[::-1][:3]
    return [{"crop": str(model.classes_[i]), "score": round(float(probabilities[i]), 4)} for i in top]
