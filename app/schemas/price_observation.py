from pydantic import BaseModel, Field, model_validator
from typing import Optional
from decimal import Decimal
from datetime import datetime


class PriceObservationCreate(BaseModel):
    product_id: int = Field(..., gt=0)
    retailer_id: int = Field(..., gt=0)

    pincode: str = Field(..., min_length=6, max_length=6)

    selling_price: Decimal = Field(..., ge=0)
    mrp: Optional[Decimal] = Field(default=None, ge=0)

    discount_amount: Optional[Decimal] = Field(default=None, ge=0)

    is_available: bool = True

    source: str = Field(..., min_length=1, max_length=100)
    source_reference: Optional[str] = None
    idempotency_key: Optional[str] = Field(
        default=None,
        max_length=100
    )
    observed_at: Optional[datetime] = None

    @model_validator(mode="after")
    def validate_price_details(self):
        if self.mrp is not None:
            if self.selling_price > self.mrp:
                raise ValueError("Selling price cannot exceed MRP")

            expected_discount = self.mrp - self.selling_price

            if self.discount_amount is not None:
                if self.discount_amount != expected_discount:
                    raise ValueError(
                        "Discount amount must equal MRP minus selling price"
                    )

        return self

class PriceObservationResponse(PriceObservationCreate):
    id: int
    created_at: datetime