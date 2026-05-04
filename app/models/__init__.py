"""SQLAlchemy ORM models"""

from __future__ import annotations

from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(320), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)


class PharmacyChain(Base):
    __tablename__ = "pharmacy_chains"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)

    outlets: Mapped[list[PharmacyOutlet]] = relationship(
        "PharmacyOutlet", back_populates="chain"
    )
    drug_prices: Mapped[list[ChainDrugPrice]] = relationship(
        "ChainDrugPrice", back_populates="chain"
    )


class Drug(Base):
    __tablename__ = "drugs"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    brand_name: Mapped[str] = mapped_column(String(255), nullable=False)
    active_substance: Mapped[str] = mapped_column(String(255), nullable=False, index=True)

    chain_prices: Mapped[list[ChainDrugPrice]] = relationship(
        "ChainDrugPrice", back_populates="drug"
    )
    stocks: Mapped[list[OutletStock]] = relationship("OutletStock", back_populates="drug")


class ChainDrugPrice(Base):
    __tablename__ = "chain_drug_prices"
    __table_args__ = (UniqueConstraint("chain_id", "drug_id", name="uq_chain_drug"),)

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    chain_id: Mapped[int] = mapped_column(
        ForeignKey("pharmacy_chains.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    drug_id: Mapped[int] = mapped_column(
        ForeignKey("drugs.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    price: Mapped[float] = mapped_column(nullable=False)

    chain: Mapped[PharmacyChain] = relationship("PharmacyChain", back_populates="drug_prices")
    drug: Mapped[Drug] = relationship("Drug", back_populates="chain_prices")


class PharmacyOutlet(Base):
    __tablename__ = "pharmacy_outlets"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    city: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    address: Mapped[str] = mapped_column(String(512), nullable=False)
    chain_id: Mapped[int] = mapped_column(
        ForeignKey("pharmacy_chains.id", ondelete="RESTRICT"), nullable=False, index=True
    )

    chain: Mapped[PharmacyChain] = relationship("PharmacyChain", back_populates="outlets")
    stocks: Mapped[list[OutletStock]] = relationship(
        "OutletStock", back_populates="outlet", cascade="all, delete-orphan"
    )


class OutletStock(Base):
    __tablename__ = "outlet_stocks"
    __table_args__ = (UniqueConstraint("outlet_id", "drug_id", name="uq_outlet_drug"),)

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    outlet_id: Mapped[int] = mapped_column(
        ForeignKey("pharmacy_outlets.id", ondelete="CASCADE"), nullable=False, index=True
    )
    drug_id: Mapped[int] = mapped_column(
        ForeignKey("drugs.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    quantity: Mapped[int] = mapped_column(nullable=False)

    outlet: Mapped[PharmacyOutlet] = relationship("PharmacyOutlet", back_populates="stocks")
    drug: Mapped[Drug] = relationship("Drug", back_populates="stocks")
