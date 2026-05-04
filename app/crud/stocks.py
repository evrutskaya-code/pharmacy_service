"""Outlet stock CRUD"""

from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models
from app.schemas.stock import OutletStockCreate, OutletStockUpdate


def list_stocks(db: Session) -> list[models.OutletStock]:
    return list(db.scalars(select(models.OutletStock).order_by(models.OutletStock.id)))


def get_stock(db: Session, stock_id: int) -> Optional[models.OutletStock]:
    return db.get(models.OutletStock, stock_id)


def get_stock_by_outlet_and_drug(
    db: Session, outlet_id: int, drug_id: int
) -> Optional[models.OutletStock]:
    return db.scalar(
        select(models.OutletStock).where(
            models.OutletStock.outlet_id == outlet_id,
            models.OutletStock.drug_id == drug_id,
        )
    )


def create_stock(db: Session, data: OutletStockCreate) -> models.OutletStock:
    row = models.OutletStock(
        outlet_id=data.outlet_id,
        drug_id=data.drug_id,
        quantity=data.quantity,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def update_stock(
    db: Session, row: models.OutletStock, data: OutletStockUpdate
) -> models.OutletStock:
    if data.outlet_id is not None:
        row.outlet_id = data.outlet_id
    if data.drug_id is not None:
        row.drug_id = data.drug_id
    if data.quantity is not None:
        row.quantity = data.quantity
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def delete_stock(db: Session, row: models.OutletStock) -> None:
    db.delete(row)
    db.commit()
