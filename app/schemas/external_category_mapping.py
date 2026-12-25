
from pydantic import BaseModel, Field, ConfigDict


class ExternalCategoryMappingCreate(BaseModel):
    source: str = Field(min_length=2, max_length=100)
    external_category: str = Field(min_length=2, max_length=500)
    category_id: int = Field(gt=0)
    subcategory_id: int | None = Field(default=None, gt=0)
    confidence: float = Field(default=100.0, ge=0, le=100)


class ExternalCategoryMappingResponse(BaseModel):
    id: int
    source: str
    external_category: str
    category_id: int
    subcategory_id: int | None
    confidence: float
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
