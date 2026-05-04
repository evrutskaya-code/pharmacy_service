"""Business search endpoint (public read)"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.business import PharmacyOfferRead
from app.services.offers import search_offers

router = APIRouter(prefix="/business", tags=["business"])


@router.get("/search", response_model=list[PharmacyOfferRead])
def search_pharmacy_offers(
    city: str = Query(min_length=1, max_length=255),
    active_substance: str = Query(min_length=1, max_length=255),
    quantity: int = Query(gt=0),
    db: Session = Depends(get_db),
) -> list[PharmacyOfferRead]:
    return search_offers(db, city=city, active_substance=active_substance, min_quantity=quantity)
