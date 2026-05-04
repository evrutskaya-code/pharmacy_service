"""Business search response schema"""

from pydantic import BaseModel, ConfigDict, Field


class PharmacyOfferRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    drug_id: int
    brand_name: str
    active_substance: str
    price: float = Field(description="Price in the outlet's pharmacy chain")
    chain_id: int
    chain_name: str
    outlet_id: int
    city: str
    address: str
    available_quantity: int
