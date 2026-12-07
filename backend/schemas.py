import os
from decimal import Decimal
from typing import Literal
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, field_validator

Category = Literal["electronics","clothing","grocery"]
Status = Literal["Pending","Processing","Completed","Failed"]

class Order(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    request_id: str = Field(min_length=1, max_length=96)
    customer_id: str = Field(min_length=1, max_length=64)
    product_name: str = Field(min_length=1, max_length=100)
    category: Category
    quantity: int = Field(ge=1, le=1000)
    unit_price: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    region: str = Field(min_length=1, max_length=80)
    timestamp: AwareDatetime | None = None

class Config(BaseModel):
    model_config = ConfigDict(extra="forbid", validate_default=True)
    rate: int = Field(default_factory=lambda: int(os.getenv("GEN_RATE","5")), ge=1, le=int(os.getenv("MAX_RATE","500")))
    weights: list[int] = Field(default_factory=lambda:[34,33,33], min_length=3, max_length=3)
    duration: int = Field(default=0, ge=0, le=86400)
    spike_rate: int = Field(default=1, ge=1, le=int(os.getenv("MAX_RATE","500")))
    spike_seconds: int = Field(default=0, ge=0, le=300)

    @field_validator("weights")
    @classmethod
    def percentages(cls, v):
        if min(v)<0 or sum(v)!=100:
            raise ValueError("Three percentages must add to 100")
        return v

