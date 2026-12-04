from datetime import date
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class Status(StrEnum):
    ACTIVE = "active"
    PENDING = "pending"
    SOLD = "sold"


class Listing(BaseModel):
    """One property listing from one MLS feed"""

    model_config = ConfigDict(frozen=True, populate_by_name=True)

    id: str
    source: str
    address: str
    city: str
    state: str
    zip: str
    price: float = Field(gt=0)
    bedrooms: float = Field(ge=0)
    bathrooms: float = Field(ge=0)
    sqft: int = Field(gt=0)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    listed_date: date = Field(alias="listedDate")
    status: Status
    description: str = ""

    @property
    def key(self) -> tuple[str, str]:
        """Globally unique identity . 'id' is alone unique within a source"""
        return (self.source, self.id)

