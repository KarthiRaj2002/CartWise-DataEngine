from pydantic import BaseModel, Field, model_validator
from typing import Optional, Literal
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

    source: Literal[
        "manual_test",
        "retailer_api",
        "community_report",
        "admin_verified",
    ]
    source_reference: Optional[str] = None
    idempotency_key: str = Field(..., min_length=1, max_length=100)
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


class PublicPriceObservationCreate(PriceObservationCreate):
    source: Literal["community_report"]


class PriceObservationResponse(BaseModel):
    id: int

    product_id: int
    retailer_id: int
    pincode: str

    selling_price: Decimal
    mrp: Optional[Decimal] = None
    discount_amount: Optional[Decimal] = None

    is_available: bool
    source: str
    source_reference: Optional[str] = None
    idempotency_key: Optional[str] = None

    verification_status: Literal[
        "pending",
        "verified",
        "rejected",
    ]
    reviewed_at: Optional[datetime] = None
    verification_note: Optional[str] = None
    observed_at: Optional[datetime] = None
    created_at: datetime

    product_name: Optional[str] = None
    brand: Optional[str] = None
    retailer_name: Optional[str] = None
    is_test_data: bool = False

class PriceObservationListResponse(BaseModel):
    success: bool
    count: int
    product_id: int
    pincode: Optional[str] = None
    observations: list[PriceObservationResponse]

class PriceObservationCreateResponse(BaseModel):
    success: bool
    price_observation: PriceObservationResponse

class PriceComparisonSummary(BaseModel):
    lowest_price: Optional[Decimal] = None
    highest_price: Optional[Decimal] = None
    average_price: Optional[Decimal] = None
    potential_savings: Optional[Decimal] = None


class PriceComparisonObservation(BaseModel):
    product_id: int
    product_name: str
    brand: Optional[str] = None

    retailer_id: int
    retailer_name: str
    pincode: str

    selling_price: Decimal
    mrp: Optional[Decimal] = None
    discount_amount: Optional[Decimal] = None

    is_available: bool
    source: str

    verification_status: Literal[
        "pending",
        "verified",
        "rejected",
    ]

    reviewed_at: Optional[datetime] = None
    verification_note: Optional[str] = None

    observed_at: datetime

    freshness_status: Literal["fresh", "stale"]
    is_test_data: bool


class PriceComparisonData(BaseModel):
    product_id: int
    pincode: str

    summary: PriceComparisonSummary

    retailer_count: int
    available_retailer_count: int

    cheapest_price: Optional[PriceComparisonObservation] = None

    prices: list[PriceComparisonObservation]
    stale_prices: list[PriceComparisonObservation]
    test_data_observations: list[PriceComparisonObservation]
    pending_observations: list[PriceComparisonObservation]
    rejected_observations: list[PriceComparisonObservation]
    unavailable_retailers: list[PriceComparisonObservation]


class PriceComparisonResponse(BaseModel):
    success: bool
    comparison: PriceComparisonData

class PriceObservationReview(BaseModel):
    status: Literal["verified", "rejected"]
    verification_note: Optional[str] = Field(
        default=None,
        max_length=500,
    )