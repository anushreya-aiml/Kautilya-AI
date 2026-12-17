
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


# ---------- Depot ----------

class DepotBase(BaseModel):
    name: str = Field(max_length=100)
    region: str = Field(max_length=50)
    latitude: float
    longitude: float
    capacity: int = Field(gt=0)


class DepotCreate(DepotBase):
    pass


class DepotRead(DepotBase):
    model_config = ConfigDict(from_attributes=True)
    id: int


# ---------- StockItem ----------

class StockItemBase(BaseModel):
    item: str = Field(max_length=50)
    quantity: int = Field(ge=0)
    unit: str = Field(max_length=20)


class StockItemCreate(StockItemBase):
    depot_id: int


class StockItemRead(StockItemBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    depot_id: int


# ---------- Incident ----------

class IncidentBase(BaseModel):
    title: str = Field(max_length=150)
    region: str = Field(max_length=50)
    severity: int = Field(ge=1, le=5)
    description: str


class IncidentCreate(IncidentBase):
    pass


class IncidentRead(IncidentBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    status: str
    created_at: datetime


# ---------- ML Severity Prediction ----------

class SeverityPredictionRequest(BaseModel):
    description: str = Field(min_length=5, max_length=2000)


class SeverityPredictionResponse(BaseModel):
    predicted_severity: int = Field(ge=1, le=5)

