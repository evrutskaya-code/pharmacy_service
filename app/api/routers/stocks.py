"""Outlet stock routes"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app import models
from app.crud import stocks as stocks_crud
from app.database import get_db
from app.schemas.stock import OutletStockCreate, OutletStockRead, OutletStockUpdate

router = APIRouter(prefix="/stocks", tags=["stocks"])


def _validate_fks(db: Session, outlet_id: int, drug_id: int) -> None:
    if db.get(models.PharmacyOutlet, outlet_id) is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Outlet does not exist")
    if db.get(models.Drug, drug_id) is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Drug does not exist")


@router.get("", response_model=list[OutletStockRead])
def list_stocks(db: Session = Depends(get_db)) -> list[OutletStockRead]:
    return [OutletStockRead.model_validate(x) for x in stocks_crud.list_stocks(db)]


@router.get("/{stock_id}", response_model=OutletStockRead)
def get_stock(stock_id: int, db: Session = Depends(get_db)) -> OutletStockRead:
    row = stocks_crud.get_stock(db, stock_id)
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Stock not found")
    return OutletStockRead.model_validate(row)


@router.post("", response_model=OutletStockRead, status_code=status.HTTP_201_CREATED)
def create_stock(
    data: OutletStockCreate,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
) -> OutletStockRead:
    _validate_fks(db, data.outlet_id, data.drug_id)
    if stocks_crud.get_stock_by_outlet_and_drug(db, data.outlet_id, data.drug_id) is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Stock for this outlet and drug already exists",
        )
    try:
        row = stocks_crud.create_stock(db, data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Duplicate or invalid stock row",
        ) from None
    return OutletStockRead.model_validate(row)


@router.put("/{stock_id}", response_model=OutletStockRead)
def update_stock_put(
    stock_id: int,
    data: OutletStockUpdate,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
) -> OutletStockRead:
    row = stocks_crud.get_stock(db, stock_id)
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Stock not found")
    new_outlet = data.outlet_id if data.outlet_id is not None else row.outlet_id
    new_drug = data.drug_id if data.drug_id is not None else row.drug_id
    _validate_fks(db, new_outlet, new_drug)
    other = stocks_crud.get_stock_by_outlet_and_drug(db, new_outlet, new_drug)
    if other is not None and other.id != row.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Another stock row for this outlet and drug already exists",
        )
    try:
        row = stocks_crud.update_stock(db, row, data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Duplicate or invalid stock row",
        ) from None
    return OutletStockRead.model_validate(row)


@router.patch("/{stock_id}", response_model=OutletStockRead)
def update_stock_patch(
    stock_id: int,
    data: OutletStockUpdate,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
) -> OutletStockRead:
    return update_stock_put(stock_id, data, db, _)


@router.delete("/{stock_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_stock(
    stock_id: int,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
) -> None:
    row = stocks_crud.get_stock(db, stock_id)
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Stock not found")
    stocks_crud.delete_stock(db, row)
