from fastapi import APIRouter, HTTPException, status

from app.database import DbSession
from app import models, schemas


router = APIRouter(prefix="/depots", tags=["depots"])


@router.post(
    "/",
    response_model=schemas.DepotRead,
    status_code=status.HTTP_201_CREATED
)
def create_depot(payload: schemas.DepotCreate, db: DbSession):
    depot = models.Depot(**payload.model_dump())
    db.add(depot)
    db.commit()
    db.refresh(depot)
    return depot


@router.get(
    "/",
    response_model=list[schemas.DepotRead]
)
def list_depots(db: DbSession, region: str | None = None):
    query = db.query(models.Depot)

    if region:
        query = query.filter(models.Depot.region == region)

    return query.all()


@router.get(
    "/{depot_id}",
    response_model=schemas.DepotRead
)
def get_depot(depot_id: int, db: DbSession):
    depot = db.get(models.Depot, depot_id)

    if depot is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Depot not found"
        )

    return depot


@router.delete(
    "/{depot_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_depot(depot_id: int, db: DbSession):
    depot = db.get(models.Depot, depot_id)

    if depot is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Depot not found"
        )

    db.delete(depot)
    db.commit()