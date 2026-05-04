"""Outlet stock schemas"""

from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class OutletStockCreate(BaseModel):
    outlet_id: int
    drug_id: int
    quantity: int = Field(ge=0)


class OutletStockUpdate(BaseModel):
    outlet_id: Optional[int] = None
    drug_id: Optional[int] = None
    quantity: Optional[int] = Field(default=None, ge=0)


class OutletStockRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    outlet_id: int
    drug_id: int
    quantity: int
