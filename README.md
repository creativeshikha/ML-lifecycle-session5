---
title: Bike Price Estimator
sdk: docker
app_port: 7860
---

# Bike Price Estimator

The Streamlit app estimates used-bike prices in rupees using the saved v1 model. It loads the model directly from `models/bike_price_v1.joblib`.

## Run locally

From the project folder on macOS or Linux:

```bash
python -m venv deploy_test_env
source deploy_test_env/bin/activate
python -m pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Live demo (Streamlit)

Pending deployment. Deploy the public `bike_price_api` repository with `streamlit_app.py` as the entry point. Python 3.12 matches the original training environment. Add the live URL here after verifying it in a private browser window.

## Live demo (Hugging Face)

Pending deployment. Create a public Docker Space named `bike_price_space`. Upload this README, the Dockerfile, the app, the requirements file, and `models/bike_price_v1.joblib` with its folder path intact. Add the live URL here after the Space is running.

## Compare the two demos

Use these same inputs on both hosts.

| Age (years) | Distance (km) | Engine (cc) | Owners | Brand tier | Expected price |
| --- | --- | --- | --- | --- | --- |
| 4 | 32,000 | 150 | 1 | 2 | ₹90,023 |
| 2 | 12,000 | 125 | 1 | 2 | ₹93,460 |
| 7 | 48,000 | 200 | 2 | 2 | ₹90,139 |
