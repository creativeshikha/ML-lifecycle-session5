from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

app = FastAPI(title="Bike Price API")
MODEL_VERSION = "v1"
MODEL_PATH = Path(__file__).resolve().parent / "models" / "bike_price_v1.joblib"
model = joblib.load(MODEL_PATH)
FEATURE_COLUMNS = list(model.feature_names_in_)


class BikeListing(BaseModel):
    age_years: float = Field(ge=0, le=30, allow_inf_nan=False)
    km_driven: float = Field(ge=0, allow_inf_nan=False)
    engine_cc: float = Field(ge=70, le=500, allow_inf_nan=False)
    owner_count: int = Field(ge=1, le=5)
    brand_tier: int = Field(ge=1, le=3)


@app.exception_handler(RequestValidationError)
async def invalid_input(request: Request, exc: RequestValidationError):
    fields = list(dict.fromkeys(
        str(error["loc"][-1]) if error["loc"] and error["type"] != "json_invalid"
        else "body"
        for error in exc.errors()
    ))
    return JSONResponse(
        status_code=422,
        content={"error": "invalid_input", "fields": fields},
    )


@app.get("/health")
def health():
    return {"status": "ok", "model_version": MODEL_VERSION}


@app.post("/predict")
def predict(listing: BikeListing):
    row = pd.DataFrame([listing.model_dump()], columns=FEATURE_COLUMNS)
    price = int(round(model.predict(row)[0]))
    return {"predicted_price_inr": price, "model_version": MODEL_VERSION}
