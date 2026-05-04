"""Pharmacy chain CRUD"""

from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models
from app.schemas.chain import PharmacyChainCreate, PharmacyChainUpdate


def list_chains(db: Session) -> list[models.PharmacyChain]:
    return list(db.scalars(select(models.PharmacyChain).order_by(models.PharmacyChain.id)))


def get_chain(db: Session, chain_id: int) -> Optional[models.PharmacyChain]:
    return db.get(models.PharmacyChain, chain_id)


def create_chain(db: Session, data: PharmacyChainCreate) -> models.PharmacyChain:
    row = models.PharmacyChain(name=data.name.strip())
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def update_chain(
    db: Session, row: models.PharmacyChain, data: PharmacyChainUpdate
) -> models.PharmacyChain:
    if data.name is not None:
        row.name = data.name.strip()
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def delete_chain(db: Session, row: models.PharmacyChain) -> None:
    db.delete(row)
    db.commit()
