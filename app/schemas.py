from typing import Literal

from pydantic import BaseModel, Field


class Patient(BaseModel):
    age: int = Field(ge=1, le=120)
    sex: Literal[0, 1]
    chest_pain_type: Literal[1, 2, 3, 4]
    resting_blood_pressure: int = Field(ge=50, le=250)
    cholesterol: int = Field(ge=100, le=600)
    fasting_blood_sugar: Literal[0, 1]
    resting_ecg: Literal[0, 1, 2]
    max_heart_rate: int = Field(ge=50, le=250)
    exercise_angina: Literal[0, 1]
    st_depression: float = Field(ge=0, le=10)
    st_slope: Literal[1, 2, 3]
    major_vessels: Literal[0, 1, 2, 3]
    thalassemia: Literal[3, 6, 7]


class Prediction(BaseModel):
    risk_probability: float
    high_risk: bool
    model_version: str


class ModelInfo(BaseModel):
    version: str
    metrics: dict[str, float]
