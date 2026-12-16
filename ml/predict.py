import joblib
import pandas as pd

model = joblib.load("ml/model.joblib")

FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]

RANGES = {
    "N": (0, 200),
    "P": (0, 200),
    "K": (0, 250),
    "temperature": (0, 50),
    "humidity": (0, 100),
    "ph": (0, 14),
    "rainfall": (0, 400),
}

def validate(values):
    errors = []
    for name in FEATURES:
        if name not in values or values[name] == None or values[name] ==  "":
            errors.append(f"{name} is missing.")
            continue
        try:
            number = float(values[name])
        except(TypeError, ValueError):
            errors.append(f"{name} must be a number.")
            continue
        low,high = RANGES[name]
        if not(low <= number <= high):
            errors.append(f"{name} must be a between {low} and {high}.")
            continue

    return errors

def predict_top3(values):
    errors = validate(values)

    if errors:
        return{"ok": False,
               "errors": errors}

    row = pd.DataFrame([[float(values[name]) for name in FEATURES]], columns=FEATURES)
    probabilities = model.predict_proba(row)[0]
    top_pos = probabilities.argsort()[::-1][:3]

    results = []
    for i in top_pos:
        results.append({"crop": model.classes_[i], "score": round(float(probabilities[i]) ,4)})

    return {"ok": True, "recommendations": results}

if __name__ == "__main__":
    # Test 1: normal input (first rice row)
    print(predict_top3({"N": 90, "P": 42, "K": 43, "temperature": 20.9,
                        "humidity": 82, "ph": 6.5, "rainfall": 202.9}))

    # Test 2: missing value (no rainfall)
    print(predict_top3({"N": 90, "P": 42, "K": 43, "temperature": 20.9,
                        "humidity": 82, "ph": 6.5}))

    # Test 3: impossible value (pH 15)
    print(predict_top3({"N": 90, "P": 42, "K": 43, "temperature": 20.9,
                        "humidity": 82, "ph": 15, "rainfall": 202.9}))
