"""Chain drug price schemas"""

from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ChainDrugPriceCreate(BaseModel):
    chain_id: int
    drug_id: int
    price: float = Field(gt=0)


class ChainDrugPriceUpdate(BaseModel):
    chain_id: Optional[int] = None
    drug_id: Optional[int] = None
    price: Optional[float] = Field(default=None, gt=0)


class ChainDrugPriceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    chain_id: int
    drug_id: int
    price: float
