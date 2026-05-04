"""Drug schemas"""

from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class DrugCreate(BaseModel):
    brand_name: str = Field(min_length=1, max_length=255)
    active_substance: str = Field(min_length=1, max_length=255)


class DrugUpdate(BaseModel):
    brand_name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    active_substance: Optional[str] = Field(default=None, min_length=1, max_length=255)


class DrugRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    brand_name: str
    active_substance: str
