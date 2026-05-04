"""Pharmacy chain schemas"""

from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class PharmacyChainCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)


class PharmacyChainUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=255)


class PharmacyChainRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
