import pytest
from app.models.product import ProductCreate
from app.services.product_service import ProductService, ProductNotFoundError

def test_create_product_happy_path():
    """Prueba el flujo feliz de creación de un producto."""
    service = ProductService()
    
    # Crear un nuevo producto
    product_in = ProductCreate(
        name="Teclado Mecánico RGB",
        price=89.99,
        stock=25,
        category="Electronics",
        discount_rate=0.05
    )
    
    product = service.create_product(product_in)
    
    assert product.id is not None
    assert product.name == "Teclado Mecánico RGB"
    assert product.price == 89.99
    assert product.stock == 25
    assert product.category == "Electronics"
    assert product.discount_rate == 0.05

def test_get_product_happy_path():
    """Prueba la obtención de un producto existente."""
    service = ProductService()
    
    # Obtener uno de los productos precargados
    products = service.get_all_products()
    assert len(products) > 0
    
    first_product = products[0]
    fetched_product = service.get_product(first_product.id)
    
    assert fetched_product.id == first_product.id
    assert fetched_product.name == first_product.name

# NOTA PARA EL LECTOR:
# Este conjunto de pruebas está incompleto de forma intencional.
# Faltan pruebas para:
# - Validación de precios negativos o stock negativo (Pydantic models)
# - Comportamiento de calculate_final_price con stock > 100 o volumen de compra >= 10
# - Excepciones como InsufficientStockError e InvalidDiscountError
# - El cálculo de estadísticas generales del inventario
# - Las funciones auxiliares de app/utils/helpers.py
#
# Utiliza Qodo Cover para generar automáticamente las pruebas restantes y alcanzar 100% de cobertura.
