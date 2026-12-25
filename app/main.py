
from fastapi import FastAPI, HTTPException, Header, Depends, Query
import secrets
from app.services.ingestion_service import (
    import_open_food_facts_products,
    import_open_food_facts_by_barcode,
)
from app.db.database import test_database_connection
from app.core.config import settings

from app.schemas.product import ProductCreate, ProductResponse
from app.services.product_service import (
    create_product,
    get_all_products,
    search_products,
    count_products,
    
)

from app.schemas.external_category_mapping import (
    ExternalCategoryMappingCreate,
)

from app.services.external_category_mapping_service import (
    create_external_category_mapping,
    get_external_category_mapping,
)

from app.services.price_comparison_service import compare_product_prices

from app.schemas.retailer import RetailerCreate, RetailerPincodeCreate
from app.services.retailer_service import (
    create_retailer,
    get_all_retailers,
    add_retailer_pincode,
    is_retailer_active,
    is_retailer_serviceable,
)

from app.schemas.price_observation import (
    PublicPriceObservationCreate,
    PriceObservationReview,
    PriceObservationListResponse,
    PriceObservationCreateResponse,
    PriceComparisonResponse,
)

from app.services.price_observation_service import (
    create_price_observation,
    get_price_observations,
)

from app.services.verification_service import review_price_observation

from app.schemas.category import (
    CategoryCreate,
    CategoryUpdate,
    SubcategoryCreate,
    SubcategoryUpdate,
)

from app.services.category_service import (
    create_category,
    get_categories,
    update_category,
    get_category_by_id,
    create_subcategory,
    get_subcategories,
    update_subcategory,
    get_subcategory_by_id,
    get_category_tree,
)


def verify_admin_key(x_admin_api_key: str = Header(...)):
    if not settings.ADMIN_API_KEY:
        raise HTTPException(
            status_code=503,
            detail="Admin authentication is not configured",
        )

    if not secrets.compare_digest(
        x_admin_api_key,
        settings.ADMIN_API_KEY,
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid admin API key",
        )

    return True


app = FastAPI(
    title=settings.APP_NAME,
    description="Free and open-source product data intelligence engine",
    version="1.0.0",
)


# -----------------------------
# GENERAL API
# -----------------------------

@app.get("/")
def root():
    return {
        "success": True,
        "message": "Welcome to CartWise Data Engine",
        "status": "running",
    }


@app.get("/health")
def health_check():
    try:
        database = test_database_connection()

        return {
            "success": True,
            "api": "healthy",
            "database": "connected",
            "database_name": database,
        }

    except Exception:
        return {
            "success": False,
            "api": "healthy",
            "database": "disconnected",
        }


# -----------------------------
# PRODUCT API
# -----------------------------

@app.post("/api/v1/products", response_model=ProductResponse)
def add_product(product: ProductCreate):
    try:
        return create_product(product)

    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )


@app.get("/api/v1/products")
def list_products():
    try:
        products = get_all_products()

        return {
            "success": True,
            "count": len(products),
            "products": products,
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve products",
        )


@app.get("/api/v1/products/search")
def search_product_catalogue(
    q: str | None = None,
    category_id: int | None = None,
    subcategory_id: int | None = None,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    sort_by: str = "name_asc",
):
    if q is not None and not q.strip():
        raise HTTPException(
            status_code=400,
            detail="Search query cannot be empty",
        )

    if category_id is not None and category_id <= 0:
        raise HTTPException(
            status_code=400,
            detail="Invalid category ID",
        )

    if subcategory_id is not None and subcategory_id <= 0:
        raise HTTPException(
            status_code=400,
            detail="Invalid subcategory ID",
        )

    try:
        search_term = q.strip() if q else None

        products = search_products(
            search=search_term,
            category_id=category_id,
            subcategory_id=subcategory_id,
            limit=limit,
            offset=offset,
            sort_by=sort_by,
        )

        total = count_products(
            search=search_term,
            category_id=category_id,
            subcategory_id=subcategory_id,
        )

        return {
            "success": True,
            "count": len(products),
            "total": total,
            "limit": limit,
            "offset": offset,
            "has_more": offset + len(products) < total,
            "query": search_term,
            "category_id": category_id,
            "subcategory_id": subcategory_id,
            "products": products,
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to search products",
        )


# -----------------------------
# RETAILER API
# -----------------------------

@app.post("/api/v1/retailers")
def register_retailer(retailer: RetailerCreate):
    try:
        return {
            "success": True,
            "retailer": create_retailer(retailer),
        }

    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )


@app.get("/api/v1/retailers")
def list_retailers():
    try:
        retailers = get_all_retailers()

        return {
            "success": True,
            "count": len(retailers),
            "retailers": retailers,
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve retailers",
        )


@app.post("/api/v1/retailers/{retailer_id}/pincodes")
def register_retailer_pincode(
    retailer_id: int,
    pincode: RetailerPincodeCreate,
):
    try:
        return {
            "success": True,
            "serviceability": add_retailer_pincode(
                retailer_id,
                pincode,
            ),
        }

    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )


# -----------------------------
# PRICE OBSERVATION API
# -----------------------------

@app.post(
    "/api/v1/price-observations",
    response_model=PriceObservationCreateResponse,
)
def add_price_observation(observation: PublicPriceObservationCreate):
    try:
        if not is_retailer_active(observation.retailer_id):
            raise HTTPException(
                status_code=404,
                detail="Retailer does not exist or is inactive",
            )

        if not is_retailer_serviceable(
            observation.retailer_id,
            observation.pincode,
        ):
            raise HTTPException(
                status_code=400,
                detail="Retailer does not deliver to this pincode",
            )

        price_observation = create_price_observation(observation)

        return {
            "success": True,
            "price_observation": price_observation,
        }

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error),
        )

    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )


@app.get(
    "/api/v1/price-observations/{product_id}",
    response_model=PriceObservationListResponse,
)
def list_price_observations(
    product_id: int,
    pincode: str | None = None,
):
    try:
        observations = get_price_observations(product_id, pincode)

        return {
            "success": True,
            "count": len(observations),
            "product_id": product_id,
            "pincode": pincode,
            "observations": observations,
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve price observations",
        )


@app.get(
    "/api/v1/price-comparison/{product_id}",
    response_model=PriceComparisonResponse,
)
def compare_prices(
    product_id: int,
    pincode: str,
):
    if len(pincode) != 6 or not pincode.isdigit():
        raise HTTPException(
            status_code=400,
            detail="Please provide a valid six-digit PIN code",
        )

    try:
        result = compare_product_prices(product_id, pincode)

        return {
            "success": True,
            "comparison": result,
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to compare product prices",
        )


@app.patch("/api/v1/price-observations/{observation_id}/review")
def review_observation(
    observation_id: int,
    review: PriceObservationReview,
    authorized: bool = Depends(verify_admin_key),
):
    try:
        result = review_price_observation(
            observation_id=observation_id,
            status=review.status,
            verification_note=review.verification_note,
        )

        if result is None:
            raise HTTPException(
                status_code=404,
                detail="Pending community observation not found or already reviewed",
            )

        return {
            "success": True,
            "message": f"Price observation {review.status}",
            "price_observation": result,
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to review price observation",
        )


# -----------------------------
# CATEGORY API
# -----------------------------

@app.post("/api/v1/categories")
def add_category(category: CategoryCreate):
    try:
        return create_category(category)

    except Exception as error:
        raise HTTPException(
            status_code=409,
            detail=str(error),
        )


@app.get("/api/v1/categories")
def list_categories(include_inactive: bool = False):
    return get_categories(include_inactive)


@app.get("/api/v1/categories/tree")
def list_category_tree():
    return {
        "success": True,
        "categories": get_category_tree(),
    }


@app.patch("/api/v1/categories/{category_id}")
def edit_category(
    category_id: int,
    category: CategoryUpdate,
):
    result = update_category(category_id, category)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Category not found",
        )

    return result


# -----------------------------
# SUBCATEGORY API
# -----------------------------

@app.post("/api/v1/subcategories")
def add_subcategory(subcategory: SubcategoryCreate):
    parent = get_category_by_id(subcategory.category_id)

    if parent is None:
        raise HTTPException(
            status_code=404,
            detail="Category not found",
        )

    if not parent["is_active"]:
        raise HTTPException(
            status_code=400,
            detail="Cannot add a subcategory to an inactive category",
        )

    try:
        return create_subcategory(subcategory)

    except Exception as error:
        raise HTTPException(
            status_code=409,
            detail=str(error),
        )


@app.get("/api/v1/subcategories")
def list_subcategories(
    category_id: int | None = None,
    include_inactive: bool = False,
):
    return get_subcategories(category_id, include_inactive)


@app.patch("/api/v1/subcategories/{subcategory_id}")
def edit_subcategory(
    subcategory_id: int,
    subcategory: SubcategoryUpdate,
):
    result = update_subcategory(subcategory_id, subcategory)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Subcategory not found",
        )

    return result

# -----------------------------
# DATA INGESTION API
# -----------------------------

@app.post("/api/v1/ingestion/open-food-facts")
def ingest_open_food_facts(
    query: str = Query(..., min_length=2, max_length=100),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=100),
    authorized: bool = Depends(verify_admin_key),
):
    try:
        result = import_open_food_facts_products(
            query=query,
            page=page,
            page_size=page_size,
        )

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Open Food Facts ingestion failed",
        )
        
@app.post("/api/v1/ingestion/open-food-facts/barcode")
def ingest_open_food_facts_barcode(
    barcode: str = Query(..., min_length=8, max_length=14),
    authorized: bool = Depends(verify_admin_key),
):
    try:
        result = import_open_food_facts_by_barcode(barcode)
        return result

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Open Food Facts barcode ingestion failed",
        )
        

# -----------------------------
# EXTERNAL CATEGORY MAPPING API
# -----------------------------

@app.post("/api/v1/category-mappings")
def add_external_category_mapping(
    mapping: ExternalCategoryMappingCreate,
    authorized: bool = Depends(verify_admin_key),
):
    try:
        result = create_external_category_mapping(mapping)

        return {
            "success": True,
            "mapping": result,
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to create category mapping",
        )


@app.get("/api/v1/category-mappings/lookup")
def lookup_external_category_mapping(
    source: str = Query(..., min_length=2),
    external_category: str = Query(..., min_length=2),
):
    try:
        result = get_external_category_mapping(
            source,
            external_category,
        )

        return {
            "success": True,
            "found": result is not None,
            "mapping": result,
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve category mapping",
        )
