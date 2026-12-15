from pydantic import BaseModel, Field
from typing import Optional
from decimal import Decimal


class ProductCreate(BaseModel):
    barcode: Optional[str] = None
    product_name: str = Field(..., min_length=1, max_length=255)
    brand: Optional[str] = None

    category: Optional[str] = None
    subcategory: Optional[str] = None
    category_id: Optional[int] = Field(None, gt=0)
    subcategory_id: Optional[int] = Field(None, gt=0)

    quantity_value: Optional[Decimal] = None
    quantity_unit: Optional[str] = None

    image_url: Optional[str] = None

    source: Optional[str] = None
    source_product_id: Optional[str] = None


class ProductResponse(ProductCreate):
    id: int
