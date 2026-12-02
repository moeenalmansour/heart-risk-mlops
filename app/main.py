import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from app.predictor import HIGH_RISK_THRESHOLD, Predictor, load_predictor
from app.schemas import ModelInfo, Patient, Prediction


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.predictor = load_predictor(
        os.getenv("MODEL_PATH", "models/model.joblib"),
        os.getenv("METADATA_PATH", "models/metadata.json"),
    )
    yield


app = FastAPI(title="Heart Disease Risk API", lifespan=lifespan)


def get_predictor() -> Predictor:
    if app.state.predictor is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    return app.state.predictor


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/ready")
def ready():
    get_predictor()
    return {"status": "ready"}


@app.get("/model-info", response_model=ModelInfo)
def model_info():
    predictor = get_predictor()
    return ModelInfo(version=predictor.version, metrics=predictor.metrics)


@app.post("/predict", response_model=Prediction)
def predict(patient: Patient):
    predictor = get_predictor()
    probability = predictor.risk_probability(patient.model_dump())
    return Prediction(
        risk_probability=round(probability, 4),
        high_risk=probability >= HIGH_RISK_THRESHOLD,
        model_version=predictor.version,
    )
