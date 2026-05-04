"""Pharmacy chain routes"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app import models
from app.crud import chains as chains_crud
from app.database import get_db
from app.schemas.chain import PharmacyChainCreate, PharmacyChainRead, PharmacyChainUpdate

router = APIRouter(prefix="/chains", tags=["chains"])


@router.get("", response_model=list[PharmacyChainRead])
def list_chains(db: Session = Depends(get_db)) -> list[PharmacyChainRead]:
    return [PharmacyChainRead.model_validate(x) for x in chains_crud.list_chains(db)]


@router.get("/{chain_id}", response_model=PharmacyChainRead)
def get_chain(chain_id: int, db: Session = Depends(get_db)) -> PharmacyChainRead:
    row = chains_crud.get_chain(db, chain_id)
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chain not found")
    return PharmacyChainRead.model_validate(row)


@router.post("", response_model=PharmacyChainRead, status_code=status.HTTP_201_CREATED)
def create_chain(
    data: PharmacyChainCreate,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
) -> PharmacyChainRead:
    row = chains_crud.create_chain(db, data)
    return PharmacyChainRead.model_validate(row)


@router.put("/{chain_id}", response_model=PharmacyChainRead)
def update_chain_put(
    chain_id: int,
    data: PharmacyChainUpdate,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
) -> PharmacyChainRead:
    row = chains_crud.get_chain(db, chain_id)
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chain not found")
    row = chains_crud.update_chain(db, row, data)
    return PharmacyChainRead.model_validate(row)


@router.patch("/{chain_id}", response_model=PharmacyChainRead)
def update_chain_patch(
    chain_id: int,
    data: PharmacyChainUpdate,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
) -> PharmacyChainRead:
    return update_chain_put(chain_id, data, db, _)


@router.delete("/{chain_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_chain(
    chain_id: int,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
) -> None:
    row = chains_crud.get_chain(db, chain_id)
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chain not found")
    try:
        chains_crud.delete_chain(db, row)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete chain: dependent outlets or prices exist",
        ) from None
