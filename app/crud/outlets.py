"""Pharmacy outlet CRUD"""

from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models
from app.schemas.outlet import PharmacyOutletCreate, PharmacyOutletUpdate


def list_outlets(db: Session) -> list[models.PharmacyOutlet]:
    return list(db.scalars(select(models.PharmacyOutlet).order_by(models.PharmacyOutlet.id)))


def get_outlet(db: Session, outlet_id: int) -> Optional[models.PharmacyOutlet]:
    return db.get(models.PharmacyOutlet, outlet_id)


def create_outlet(db: Session, data: PharmacyOutletCreate) -> models.PharmacyOutlet:
    row = models.PharmacyOutlet(
        city=data.city.strip(),
        address=data.address.strip(),
        chain_id=data.chain_id,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def update_outlet(
    db: Session, row: models.PharmacyOutlet, data: PharmacyOutletUpdate
) -> models.PharmacyOutlet:
    if data.city is not None:
        row.city = data.city.strip()
    if data.address is not None:
        row.address = data.address.strip()
    if data.chain_id is not None:
        row.chain_id = data.chain_id
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def delete_outlet(db: Session, row: models.PharmacyOutlet) -> None:
    db.delete(row)
    db.commit()
