"""Drug CRUD"""

from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models
from app.schemas.drug import DrugCreate, DrugUpdate


def list_drugs(db: Session) -> list[models.Drug]:
    return list(db.scalars(select(models.Drug).order_by(models.Drug.id)))


def get_drug(db: Session, drug_id: int) -> Optional[models.Drug]:
    return db.get(models.Drug, drug_id)


def create_drug(db: Session, data: DrugCreate) -> models.Drug:
    row = models.Drug(
        brand_name=data.brand_name.strip(),
        active_substance=data.active_substance.strip(),
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def update_drug(db: Session, row: models.Drug, data: DrugUpdate) -> models.Drug:
    if data.brand_name is not None:
        row.brand_name = data.brand_name.strip()
    if data.active_substance is not None:
        row.active_substance = data.active_substance.strip()
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def delete_drug(db: Session, row: models.Drug) -> None:
    db.delete(row)
    db.commit()
