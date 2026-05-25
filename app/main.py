import os
from typing import List, Optional
from fastapi import FastAPI, HTTPException, status, Query
from fastapi.responses import JSONResponse

from app.models.product import Product, ProductCreate, ProductUpdate
from app.services.product_service import (
    ProductService,
    ProductNotFoundError,
    InsufficientStockError,
    InvalidDiscountError
)
from app.utils.helpers import generate_text_stats_report

app = FastAPI(
    title="Qodo Cover Demo API - Python & FastAPI",
    description="API REST de productos diseñada para demostrar generación automática de tests con Qodo Cover.",
    version="1.0.0"
)

# Instancia global única para simular base de datos
product_service = ProductService()

# --- MANEJADORES DE EXCEPCIONES ---

@app.exception_handler(ProductNotFoundError)
async def product_not_found_handler(request, exc: ProductNotFoundError):
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": str(exc), "code": "PRODUCT_NOT_FOUND"}
    )

@app.exception_handler(InsufficientStockError)
async def insufficient_stock_handler(request, exc: InsufficientStockError):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": str(exc), "code": "INSUFFICIENT_STOCK"}
    )

@app.exception_handler(InvalidDiscountError)
async def invalid_discount_handler(request, exc: InvalidDiscountError):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": str(exc), "code": "INVALID_DISCOUNT_LIMIT"}
    )

# --- ENDPOINTS REST ---

@app.get("/", tags=["General"])
async def root():
    return {
        "message": "Bienvenido a la API Demo de Productos con FastAPI y Qodo Cover",
        "documentation": "/docs",
        "system_status": "healthy"
    }

@app.get("/products", response_model=List[Product], tags=["Products"])
async def list_products():
    """Obtiene la lista completa de productos."""
    return product_service.get_all_products()

@app.post("/products", response_model=Product, status_code=status.HTTP_201_CREATED, tags=["Products"])
async def create_product(product_in: ProductCreate):
    """Crea un nuevo producto en el catálogo."""
    return product_service.create_product(product_in)

@app.get("/products/stats", tags=["Statistics"])
async def get_inventory_stats(format: Optional[str] = Query(None, description="Si es 'text', devuelve reporte legible.")):
    """Obtiene métricas y estadísticas del stock del inventario."""
    stats = product_service.get_statistics()
    if format == "text":
        report = generate_text_stats_report(stats)
        return {"report": report}
    return stats

@app.get("/products/{product_id}", response_model=Product, tags=["Products"])
async def get_product(product_id: str):
    """Obtiene un producto específico por su ID."""
    return product_service.get_product(product_id)

@app.put("/products/{product_id}", response_model=Product, tags=["Products"])
async def update_product(product_id: str, product_in: ProductUpdate):
    """Actualiza campos de un producto."""
    return product_service.update_product(product_id, product_in)

@app.delete("/products/{product_id}", status_code=status.HTTP_200_OK, tags=["Products"])
async def delete_product(product_id: str):
    """Elimina un producto del catálogo."""
    product_service.delete_product(product_id)
    return {"message": f"Producto con ID {product_id} eliminado exitosamente."}

@app.post("/products/{product_id}/purchase", tags=["Transactions"])
async def purchase_product(
    product_id: str,
    quantity: int = Query(..., gt=0, description="Cantidad a comprar"),
    bypass_discount_limit: bool = Query(False, description="Autorización especial de bypass de límite de descuento")
):
    """Realiza la compra de un producto y actualiza el stock."""
    final_price = product_service.purchase_product(product_id, quantity, bypass_discount_limit)
    return {
        "message": "Compra realizada con éxito",
        "product_id": product_id,
        "quantity": quantity,
        "total_paid": final_price
    }

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "0.0.0.0")
    uvicorn.run("main:app", host=host, port=port, reload=True)
