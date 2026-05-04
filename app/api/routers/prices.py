"""Chain drug price routes"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app import models
from app.crud import prices as prices_crud
from app.database import get_db
from app.schemas.price import ChainDrugPriceCreate, ChainDrugPriceRead, ChainDrugPriceUpdate

router = APIRouter(prefix="/prices", tags=["prices"])


def _validate_fks(db: Session, chain_id: int, drug_id: int) -> None:
    if db.get(models.PharmacyChain, chain_id) is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Chain does not exist")
    if db.get(models.Drug, drug_id) is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Drug does not exist")


@router.get("", response_model=list[ChainDrugPriceRead])
def list_prices(db: Session = Depends(get_db)) -> list[ChainDrugPriceRead]:
    return [ChainDrugPriceRead.model_validate(x) for x in prices_crud.list_prices(db)]


@router.get("/{price_id}", response_model=ChainDrugPriceRead)
def get_price(price_id: int, db: Session = Depends(get_db)) -> ChainDrugPriceRead:
    row = prices_crud.get_price(db, price_id)
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Price not found")
    return ChainDrugPriceRead.model_validate(row)


@router.post("", response_model=ChainDrugPriceRead, status_code=status.HTTP_201_CREATED)
def create_price(
    data: ChainDrugPriceCreate,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
) -> ChainDrugPriceRead:
    _validate_fks(db, data.chain_id, data.drug_id)
    if prices_crud.get_price_by_chain_and_drug(db, data.chain_id, data.drug_id) is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Price for this chain and drug already exists",
        )
    try:
        row = prices_crud.create_price(db, data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Duplicate or invalid price row",
        ) from None
    return ChainDrugPriceRead.model_validate(row)


@router.put("/{price_id}", response_model=ChainDrugPriceRead)
def update_price_put(
    price_id: int,
    data: ChainDrugPriceUpdate,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
) -> ChainDrugPriceRead:
    row = prices_crud.get_price(db, price_id)
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Price not found")
    new_chain = data.chain_id if data.chain_id is not None else row.chain_id
    new_drug = data.drug_id if data.drug_id is not None else row.drug_id
    _validate_fks(db, new_chain, new_drug)
    other = prices_crud.get_price_by_chain_and_drug(db, new_chain, new_drug)
    if other is not None and other.id != row.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Another price for this chain and drug already exists",
        )
    try:
        row = prices_crud.update_price(db, row, data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Duplicate or invalid price row",
        ) from None
    return ChainDrugPriceRead.model_validate(row)


@router.patch("/{price_id}", response_model=ChainDrugPriceRead)
def update_price_patch(
    price_id: int,
    data: ChainDrugPriceUpdate,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
) -> ChainDrugPriceRead:
    return update_price_put(price_id, data, db, _)


@router.delete("/{price_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_price(
    price_id: int,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
) -> None:
    row = prices_crud.get_price(db, price_id)
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Price not found")
    prices_crud.delete_price(db, row)
