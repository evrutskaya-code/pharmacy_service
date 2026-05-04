"""Chain drug price CRUD"""

from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models
from app.schemas.price import ChainDrugPriceCreate, ChainDrugPriceUpdate


def list_prices(db: Session) -> list[models.ChainDrugPrice]:
    return list(db.scalars(select(models.ChainDrugPrice).order_by(models.ChainDrugPrice.id)))


def get_price(db: Session, price_id: int) -> Optional[models.ChainDrugPrice]:
    return db.get(models.ChainDrugPrice, price_id)


def get_price_by_chain_and_drug(
    db: Session, chain_id: int, drug_id: int
) -> Optional[models.ChainDrugPrice]:
    return db.scalar(
        select(models.ChainDrugPrice).where(
            models.ChainDrugPrice.chain_id == chain_id,
            models.ChainDrugPrice.drug_id == drug_id,
        )
    )


def create_price(db: Session, data: ChainDrugPriceCreate) -> models.ChainDrugPrice:
    row = models.ChainDrugPrice(
        chain_id=data.chain_id,
        drug_id=data.drug_id,
        price=data.price,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def update_price(
    db: Session, row: models.ChainDrugPrice, data: ChainDrugPriceUpdate
) -> models.ChainDrugPrice:
    if data.chain_id is not None:
        row.chain_id = data.chain_id
    if data.drug_id is not None:
        row.drug_id = data.drug_id
    if data.price is not None:
        row.price = data.price
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def delete_price(db: Session, row: models.ChainDrugPrice) -> None:
    db.delete(row)
    db.commit()
