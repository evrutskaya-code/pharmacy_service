"""User CRUD operations"""

from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models
from app.schemas.user import UserCreate
from app.security import hash_password


def get_by_email(db: Session, email: str) -> Optional[models.User]:
    return db.scalar(select(models.User).where(models.User.email == email))


def create_user(db: Session, data: UserCreate) -> models.User:
    user = models.User(
        email=data.email.lower().strip(),
        hashed_password=hash_password(data.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def get_by_id(db: Session, user_id: int) -> Optional[models.User]:
    return db.get(models.User, user_id)
