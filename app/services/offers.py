"""Build ranked pharmacy offers for a city and active substance"""

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app import models
from app.schemas.business import PharmacyOfferRead


def _prices_by_chain_drug(db: Session, drug_ids: list[int]) -> dict[tuple[int, int], float]:
    rows = db.scalars(
        select(models.ChainDrugPrice).where(models.ChainDrugPrice.drug_id.in_(drug_ids))
    ).all()
    return {(p.chain_id, p.drug_id): float(p.price) for p in rows}


def _offers_from_stocks(
    stock_map: dict[tuple[int, int], models.OutletStock],
    outlet_by_id: dict[int, models.PharmacyOutlet],
    drug_by_id: dict[int, models.Drug],
    price_map: dict[tuple[int, int], float],
) -> list[PharmacyOfferRead]:
    offers: list[PharmacyOfferRead] = []
    for (outlet_id, drug_id), stock in stock_map.items():
        outlet = outlet_by_id.get(outlet_id)
        drug = drug_by_id.get(drug_id)
        if outlet is None or drug is None:
            continue
        price = price_map.get((outlet.chain_id, drug_id))
        if price is None:
            continue
        offers.append(
            PharmacyOfferRead(
                drug_id=drug.id,
                brand_name=drug.brand_name,
                active_substance=drug.active_substance,
                price=price,
                chain_id=outlet.chain.id,
                chain_name=outlet.chain.name,
                outlet_id=outlet.id,
                city=outlet.city,
                address=outlet.address,
                available_quantity=stock.quantity,
            )
        )
    return offers


def search_offers(
    db: Session,
    city: str,
    active_substance: str,
    min_quantity: int,
) -> list[PharmacyOfferRead]:
    substance_key = active_substance.strip().lower()

    outlets = db.scalars(
        select(models.PharmacyOutlet)
        .options(joinedload(models.PharmacyOutlet.chain))
        .where(models.PharmacyOutlet.city == city)
    ).all()

    drugs = db.scalars(
        select(models.Drug).where(func.lower(models.Drug.active_substance) == substance_key)
    ).all()

    print(outlets)
    print(drugs)
    if not outlets or not drugs:
        return []

    drug_ids = [d.id for d in drugs]
    outlet_ids = [o.id for o in outlets]

    stocks = db.scalars(
        select(models.OutletStock).where(
            models.OutletStock.outlet_id.in_(outlet_ids),
            models.OutletStock.drug_id.in_(drug_ids),
            models.OutletStock.quantity >= min_quantity,
        )
    ).all()

    stock_map = {(s.outlet_id, s.drug_id): s for s in stocks}
    outlet_by_id = {o.id: o for o in outlets}
    drug_by_id = {d.id: d for d in drugs}
    price_map = _prices_by_chain_drug(db, drug_ids)

    return sorted(
        _offers_from_stocks(stock_map, outlet_by_id, drug_by_id, price_map),
        key=lambda o: (o.price, o.drug_id, o.outlet_id),
    )
