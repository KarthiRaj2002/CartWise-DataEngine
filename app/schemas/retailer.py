from pydantic import BaseModel, Field, HttpUrl
from typing import Optional


class RetailerCreate(BaseModel):
    retailer_name: str = Field(..., min_length=1, max_length=150)
    retailer_code: str = Field(..., min_length=1, max_length=50)

    website_url: Optional[HttpUrl] = None
    description: Optional[str] = None


class RetailerResponse(RetailerCreate):
    id: int
    is_active: bool


class RetailerPincodeCreate(BaseModel):
    pincode: str = Field(..., min_length=6, max_length=6)
    is_serviceable: bool = True


class RetailerPincodeResponse(RetailerPincodeCreate):
    id: int
    retailer_id: int