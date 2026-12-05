from fastapi import FastAPI, HTTPException
from app.db.database import test_database_connection
from app.core.config import settings
from app.schemas.product import ProductCreate, ProductResponse
from app.services.product_service import (
    create_product,
    get_all_products,
    search_products,
)
from app.schemas.retailer import RetailerCreate, RetailerPincodeCreate
from app.services.retailer_service import (
    create_retailer,
    get_all_retailers,
    add_retailer_pincode,
)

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