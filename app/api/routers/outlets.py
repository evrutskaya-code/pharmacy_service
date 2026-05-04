"""Pharmacy outlet routes"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app import models
from app.crud import outlets as outlets_crud
from app.database import get_db
from app.schemas.outlet import PharmacyOutletCreate, PharmacyOutletRead, PharmacyOutletUpdate

router = APIRouter(prefix="/outlets", tags=["outlets"])


@router.get("", response_model=list[PharmacyOutletRead])
def list_outlets(db: Session = Depends(get_db)) -> list[PharmacyOutletRead]:
    return [PharmacyOutletRead.model_validate(x) for x in outlets_crud.list_outlets(db)]


@router.get("/{outlet_id}", response_model=PharmacyOutletRead)
def get_outlet(outlet_id: int, db: Session = Depends(get_db)) -> PharmacyOutletRead:
    row = outlets_crud.get_outlet(db, outlet_id)
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Outlet not found")
    return PharmacyOutletRead.model_validate(row)


@router.post("", response_model=PharmacyOutletRead, status_code=status.HTTP_201_CREATED)
def create_outlet(
    data: PharmacyOutletCreate,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
) -> PharmacyOutletRead:
    chain = db.get(models.PharmacyChain, data.chain_id)
    if chain is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Chain does not exist")
    try:
        row = outlets_crud.create_outlet(db, data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid outlet data or foreign key",
        ) from None
    return PharmacyOutletRead.model_validate(row)


@router.put("/{outlet_id}", response_model=PharmacyOutletRead)
def update_outlet_put(
    outlet_id: int,
    data: PharmacyOutletUpdate,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
) -> PharmacyOutletRead:
    row = outlets_crud.get_outlet(db, outlet_id)
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Outlet not found")
    if data.chain_id is not None and db.get(models.PharmacyChain, data.chain_id) is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Chain does not exist")
    try:
        row = outlets_crud.update_outlet(db, row, data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid outlet data or foreign key",
        ) from None
    return PharmacyOutletRead.model_validate(row)


@router.patch("/{outlet_id}", response_model=PharmacyOutletRead)
def update_outlet_patch(
    outlet_id: int,
    data: PharmacyOutletUpdate,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
) -> PharmacyOutletRead:
    return update_outlet_put(outlet_id, data, db, _)


@router.delete("/{outlet_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_outlet(
    outlet_id: int,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
) -> None:
    row = outlets_crud.get_outlet(db, outlet_id)
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Outlet not found")
    try:
        outlets_crud.delete_outlet(db, row)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete outlet",
        ) from None
