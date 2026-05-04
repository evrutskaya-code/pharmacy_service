"""Pharmacy outlet schemas"""

from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class PharmacyOutletCreate(BaseModel):
    city: str = Field(min_length=1, max_length=255)
    address: str = Field(min_length=1, max_length=512)
    chain_id: int


class PharmacyOutletUpdate(BaseModel):
    city: Optional[str] = Field(default=None, min_length=1, max_length=255)
    address: Optional[str] = Field(default=None, min_length=1, max_length=512)
    chain_id: Optional[int] = None


class PharmacyOutletRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    city: str
    address: str
    chain_id: int
