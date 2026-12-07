from fastapi import FastAPI, HTTPException, Header, Depends
import secrets
from app.db.database import test_database_connection
from app.core.config import settings
from app.schemas.product import ProductCreate, ProductResponse
from app.services.product_service import (
    create_product,
    get_all_products,
    search_products,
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
    description="Free and open-source grocery data intelligence engine",
    version="1.0.0",
)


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
def search_product_catalogue(q: str):
    if not q.strip():
        raise HTTPException(
            status_code=400,
            detail="Search query cannot be empty",
        )

    try:
        products = search_products(q.strip())

        return {
            "success": True,
            "count": len(products),
            "query": q,
            "products": products,
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to search products",
        )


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
    pincode: str = None,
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

@app.patch(
    "/api/v1/price-observations/{observation_id}/review",
)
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