from pathlib import Path

import joblib
import pandas as pd
import sklearn
import streamlit as st

MODEL_PATH = Path(__file__).resolve().parent / "models" / "bike_price_v1.joblib"


@st.cache_resource
def load_model():
    return joblib.load(MODEL_PATH)


def predict_price(model, listing):
    features = pd.DataFrame([listing], columns=model.feature_names_in_)
    return int(round(model.predict(features)[0]))


st.set_page_config(page_title="Bike Price Estimator")
st.title("Bike Price Estimator")
st.caption(f"Model v1 · scikit-learn {sklearn.__version__}")

with st.form("bike_listing"):
    listing = {
        "age_years": st.number_input("Age (years)", min_value=0, max_value=30, value=4),
        "km_driven": st.number_input("Distance driven (km)", min_value=0, value=32_000),
        "engine_cc": st.number_input("Engine capacity (cc)", min_value=70, max_value=500, value=150),
        "owner_count": st.number_input("Number of owners", min_value=1, max_value=5, value=1),
        "brand_tier": st.selectbox("Brand tier", options=[1, 2, 3], index=1),
    }
    submitted = st.form_submit_button("Predict", type="primary")

if submitted:
    price = predict_price(load_model(), listing)
    st.metric("Estimated price", f"₹{price:,}")
