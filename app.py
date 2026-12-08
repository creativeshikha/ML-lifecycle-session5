from math import isfinite
from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, jsonify, request

app = Flask(__name__)
MODEL_VERSION = "v1"
MODEL_PATH = Path(__file__).resolve().parent / "models" / "bike_price_v1.joblib"
model = joblib.load(MODEL_PATH)
FEATURE_COLUMNS = list(model.feature_names_in_)


def validate_listing(listing):
    if not isinstance(listing, dict):
        return "Expected a JSON object with the listing fields."
    for field in FEATURE_COLUMNS:
        if field not in listing:
            return f"Missing field: {field}."
        value = listing[field]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return f"{field} must be a finite number."
        try:
            if not isfinite(value):
                return f"{field} must be a finite number."
        except OverflowError:
            return f"{field} must be a finite number."
        if abs(value) > 3.4028234663852886e38:
            return f"{field} is outside the model's supported numeric range."
    if not 0 <= listing["age_years"] <= 30:
        return "age_years must be between 0 and 30."
    if listing["km_driven"] < 0:
        return "km_driven cannot be negative."
    return None


def predict_prices(listings):
    features = pd.DataFrame(listings, columns=FEATURE_COLUMNS)
    return [int(round(price)) for price in model.predict(features)]


@app.get("/health")
def health():
    return jsonify(status="ok", model_version=MODEL_VERSION)


@app.post("/predict")
def predict():
    listing = request.get_json(silent=True)
    error = validate_listing(listing)
    if error:
        return jsonify(error=error), 400
    return jsonify(
        predicted_price_inr=predict_prices([listing])[0],
        model_version=MODEL_VERSION,
    )


@app.post("/predict_batch")
def predict_batch():
    listings = request.get_json(silent=True)
    if not isinstance(listings, list) or not 1 <= len(listings) <= 100:
        return jsonify(error="Expected a JSON list of 1 to 100 listings."), 400
    for index, listing in enumerate(listings):
        error = validate_listing(listing)
        if error:
            return jsonify(error=f"Listing {index + 1}: {error}"), 400
    return jsonify(
        predicted_prices_inr=predict_prices(listings),
        model_version=MODEL_VERSION,
    )


if __name__ == "__main__":
    app.run(port=5000)
