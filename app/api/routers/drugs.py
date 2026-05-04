"""Drug routes"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app import models
from app.crud import drugs as drugs_crud
from app.database import get_db
from app.schemas.drug import DrugCreate, DrugRead, DrugUpdate

router = APIRouter(prefix="/drugs", tags=["drugs"])


@router.get("", response_model=list[DrugRead])
def list_drugs(db: Session = Depends(get_db)) -> list[DrugRead]:
    return [DrugRead.model_validate(x) for x in drugs_crud.list_drugs(db)]


@router.get("/{drug_id}", response_model=DrugRead)
def get_drug(drug_id: int, db: Session = Depends(get_db)) -> DrugRead:
    row = drugs_crud.get_drug(db, drug_id)
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Drug not found")
    return DrugRead.model_validate(row)


@router.post("", response_model=DrugRead, status_code=status.HTTP_201_CREATED)
def create_drug(
    data: DrugCreate,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
) -> DrugRead:
    row = drugs_crud.create_drug(db, data)
    return DrugRead.model_validate(row)


@router.put("/{drug_id}", response_model=DrugRead)
def update_drug_put(
    drug_id: int,
    data: DrugUpdate,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
) -> DrugRead:
    row = drugs_crud.get_drug(db, drug_id)
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Drug not found")
    row = drugs_crud.update_drug(db, row, data)
    return DrugRead.model_validate(row)


@router.patch("/{drug_id}", response_model=DrugRead)
def update_drug_patch(
    drug_id: int,
    data: DrugUpdate,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
) -> DrugRead:
    return update_drug_put(drug_id, data, db, _)


@router.delete("/{drug_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_drug(
    drug_id: int,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
) -> None:
    row = drugs_crud.get_drug(db, drug_id)
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Drug not found")
    try:
        drugs_crud.delete_drug(db, row)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete drug: dependent prices or stocks exist",
        ) from None
