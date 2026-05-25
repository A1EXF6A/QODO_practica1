import uuid
from typing import Dict, List, Optional
from app.models.product import Product, ProductCreate, ProductUpdate

class ProductServiceException(Exception):
    """Clase base para excepciones del servicio de productos."""
    pass

class ProductNotFoundError(ProductServiceException):
    """Excepción cuando un producto no existe."""
    pass

class InsufficientStockError(ProductServiceException):
    """Excepción cuando no hay suficiente stock disponible."""
    pass

class InvalidDiscountError(ProductServiceException):
    """Excepción cuando el descuento acumulado viola políticas de seguridad."""
    pass

class ProductService:
    def __init__(self):
        # Base de datos en memoria para propósitos de demostración
        self._db: Dict[str, Product] = {}
        self._initialize_mock_data()

    def _initialize_mock_data(self):
        """Inicializa algunos productos de prueba para demostraciones."""
        mock_products = [
            ProductCreate(name="Laptop Pro 16", price=1299.99, stock=15, category="Electronics", discount_rate=0.10),
            ProductCreate(name="Camiseta Algodón Organic", price=29.99, stock=120, category="Clothing", discount_rate=0.0),
            ProductCreate(name="Café Gourmet Molido", price=12.50, stock=85, category="Food", discount_rate=0.05),
            ProductCreate(name="Clean Code Book", price=39.99, stock=8, category="Books", discount_rate=0.15),
            ProductCreate(name="Auriculares Cancelación Ruido", price=199.99, stock=0, category="Electronics", discount_rate=0.20),
        ]
        for item in mock_products:
            self.create_product(item)

    def create_product(self, product_in: ProductCreate) -> Product:
        """Crea un nuevo producto en el catálogo."""
        product_id = str(uuid.uuid4())
        product = Product(
            id=product_id,
            name=product_in.name,
            price=product_in.price,
            stock=product_in.stock,
            category=product_in.category,
            discount_rate=product_in.discount_rate
        )
        self._db[product_id] = product
        return product

    def get_product(self, product_id: str) -> Product:
        """Obtiene un producto por su identificador único."""
        if product_id not in self._db:
            raise ProductNotFoundError(f"Producto con ID {product_id} no fue encontrado.")
        return self._db[product_id]

    def get_all_products(self) -> List[Product]:
        """Obtiene la lista completa de productos."""
        return list(self._db.values())

    def update_product(self, product_id: str, product_in: ProductUpdate) -> Product:
        """Actualiza parcialmente un producto existente."""
        product = self.get_product(product_id)
        update_data = product_in.model_dump(exclude_unset=True)
        
        for key, value in update_data.items():
            setattr(product, key, value)
            
        self._db[product_id] = product
        return product

    def delete_product(self, product_id: str) -> bool:
        """Elimina un producto del catálogo."""
        if product_id not in self._db:
            raise ProductNotFoundError(f"Producto con ID {product_id} no fue encontrado.")
        del self._db[product_id]
        return True

    def calculate_final_price(self, product_id: str, quantity: int, bypass_discount_limit: bool = False) -> float:
        """
        Calcula el precio final con lógica compleja de descuentos.
        
        Reglas de descuentos:
        1. Descuento base del producto (`discount_rate`).
        2. Descuento por exceso de stock: Si el stock del producto es superior a 100 unidades, 
           se añade un 10% adicional (0.10) de descuento.
        3. Descuento por volumen de compra: Si se compran 10 o más unidades, 
           se añade un 5% adicional (0.05) de descuento.
        4. Limite de Seguridad: Ningún descuento acumulado puede superar el 50% (0.50) 
           a menos que se especifique `bypass_discount_limit=True` (ej. autorización especial).
        """
        product = self.get_product(product_id)
        
        if quantity <= 0:
            raise ValueError("La cantidad de compra debe ser mayor que cero.")

        accumulated_discount = product.discount_rate
        
        # Regla 2: Descuento por exceso de stock en el almacén
        if product.stock > 100:
            accumulated_discount += 0.10
            
        # Regla 3: Descuento por cantidad de compra (volumen)
        if quantity >= 10:
            accumulated_discount += 0.05

        # Regla 4: Límite de seguridad
        if accumulated_discount > 0.50 and not bypass_discount_limit:
            raise InvalidDiscountError(
                f"El descuento acumulado del {accumulated_discount*100}% supera el límite permitido (50%). "
                f"Se requiere bypass_discount_limit para compras de este tipo."
            )

        # Aplicar el descuento al precio total
        total_base = product.price * quantity
        total_discounted = total_base * (1.0 - accumulated_discount)
        
        return round(total_discounted, 2)

    def purchase_product(self, product_id: str, quantity: int, bypass_discount_limit: bool = False) -> float:
        """Realiza la compra de un producto, decrementando su stock."""
        product = self.get_product(product_id)
        
        if product.stock < quantity:
            raise InsufficientStockError(
                f"Stock insuficiente. Solicitado: {quantity}, Disponible: {product.stock}"
            )
            
        final_price = self.calculate_final_price(product_id, quantity, bypass_discount_limit)
        product.stock -= quantity
        return final_price

    def get_statistics(self) -> dict:
        """Calcula estadísticas generales del inventario."""
        products = self.get_all_products()
        
        if not products:
            return {
                "total_products": 0,
                "total_stock": 0,
                "total_value": 0.0,
                "average_price": 0.0,
                "out_of_stock_count": 0,
                "category_distribution": {},
                "highest_discount_product": None
            }

        total_products = len(products)
        total_stock = sum(p.stock for p in products)
        total_value = sum(p.price * p.stock for p in products)
        average_price = sum(p.price for p in products) / total_products
        out_of_stock_count = sum(1 for p in products if p.stock == 0)
        
        category_distribution = {}
        for p in products:
            category_distribution[p.category] = category_distribution.get(p.category, 0) + 1

        highest_discount_product = max(products, key=lambda p: p.discount_rate)

        return {
            "total_products": total_products,
            "total_stock": total_stock,
            "total_value": round(total_value, 2),
            "average_price": round(average_price, 2),
            "out_of_stock_count": out_of_stock_count,
            "category_distribution": category_distribution,
            "highest_discount_product": {
                "id": highest_discount_product.id,
                "name": highest_discount_product.name,
                "discount_rate": highest_discount_product.discount_rate
            } if highest_discount_product.discount_rate > 0 else None
        }
