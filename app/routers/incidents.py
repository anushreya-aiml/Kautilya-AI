from pathlib import Path

import joblib
from fastapi import APIRouter, HTTPException, status

from app.database import DbSession
from app import models, schemas

router = APIRouter(prefix="/incidents", tags=["incidents"])
# Load trained severity prediction model
BASE_DIR = Path(__file__).resolve().parents[2]
MODEL_PATH = BASE_DIR / "ml" / "models" / "severity_baseline.joblib"

if not MODEL_PATH.exists():
    raise FileNotFoundError(
        f"Trained severity model not found at: {MODEL_PATH}"
    )

severity_model = joblib.load(MODEL_PATH)

@router.post(
    "/predict-severity",
    response_model=schemas.SeverityPredictionResponse,
)
def predict_incident_severity(
    payload: schemas.SeverityPredictionRequest,
):
    description = payload.description.strip()

    prediction = severity_model.predict([description])[0]

    return {
        "predicted_severity": int(prediction)
    }
@router.post("/", response_model=schemas.IncidentRead, status_code=status.HTTP_201_CREATED)
def create_incident(payload: schemas.IncidentCreate, db: DbSession):
    incident = models.Incident(**payload.model_dump())
    db.add(incident)
    db.commit()
    db.refresh(incident)
    return incident


@router.get("/", response_model=list[schemas.IncidentRead])
def list_incidents(
    db: DbSession,
    region: str | None = None,
    status_filter: str | None = None,
    min_severity: int | None = None,
):
    query = db.query(models.Incident)
    if region:
        query = query.filter(models.Incident.region == region)
    if status_filter:
        query = query.filter(models.Incident.status == status_filter)
    if min_severity is not None:
        query = query.filter(models.Incident.severity >= min_severity)
    return query.order_by(models.Incident.created_at.desc()).all()


@router.get("/{incident_id}", response_model=schemas.IncidentRead)
def get_incident(incident_id: int, db: DbSession):
    incident = db.get(models.Incident, incident_id)
    if incident is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Incident not found")
    return incident


@router.patch("/{incident_id}/status", response_model=schemas.IncidentRead)
def update_incident_status(incident_id: int, new_status: str, db: DbSession):
    incident = db.get(models.Incident, incident_id)
    if incident is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Incident not found")
    allowed = {"open", "in_progress", "resolved"}
    if new_status not in allowed:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"status must be one of {sorted(allowed)}",
        )
    incident.status = new_status
    db.commit()
    db.refresh(incident)
    return incident


@router.delete("/{incident_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_incident(incident_id: int, db: DbSession):
    incident = db.get(models.Incident, incident_id)
    if incident is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Incident not found")
    db.delete(incident)
    db.commit()
