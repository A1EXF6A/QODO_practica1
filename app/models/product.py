from typing import Optional
from pydantic import BaseModel, Field, field_validator

VALID_CATEGORIES = {"Electronics", "Clothing", "Food", "Books", "Other"}

class ProductBase(BaseModel):
    name: str = Field(..., min_length=3, max_length=100, description="Nombre del producto, entre 3 y 100 caracteres")
    price: float = Field(..., description="Precio del producto (debe ser mayor a 0)")
    stock: int = Field(..., description="Stock disponible en inventario (debe ser igual o mayor a 0)")
    category: str = Field(..., description="Categoría del producto")
    discount_rate: float = Field(default=0.0, description="Tasa de descuento de 0.0 a 1.0 (máximo 100%)")

    @field_validator("price")
    @classmethod
    def validate_price(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("El precio del producto debe ser mayor que cero")
        return v

    @field_validator("stock")
    @classmethod
    def validate_stock(cls, v: int) -> int:
        if v < 0:
            raise ValueError("El stock no puede ser negativo")
        return v

    @field_validator("category")
    @classmethod
    def validate_category(cls, v: str) -> str:
        if v not in VALID_CATEGORIES:
            raise ValueError(f"Categoría no válida. Debe ser una de: {', '.join(VALID_CATEGORIES)}")
        return v

    @field_validator("discount_rate")
    @classmethod
    def validate_discount(cls, v: float) -> float:
        if not (0.0 <= v <= 1.0):
            raise ValueError("La tasa de descuento debe estar entre 0.0 y 1.0")
        return v

class ProductCreate(ProductBase):
    pass

class ProductUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=3, max_length=100)
    price: Optional[float] = None
    stock: Optional[int] = None
    category: Optional[str] = None
    discount_rate: Optional[float] = None

    @field_validator("price")
    @classmethod
    def validate_price(cls, v: Optional[float]) -> Optional[float]:
        if v is not None and v <= 0:
            raise ValueError("El precio del producto debe ser mayor que cero")
        return v

    @field_validator("stock")
    @classmethod
    def validate_stock(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and v < 0:
            raise ValueError("El stock no puede ser negativo")
        return v

    @field_validator("category")
    @classmethod
    def validate_category(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and v not in VALID_CATEGORIES:
            raise ValueError(f"Categoría no válida. Debe ser una de: {', '.join(VALID_CATEGORIES)}")
        return v

    @field_validator("discount_rate")
    @classmethod
    def validate_discount(cls, v: Optional[float]) -> Optional[float]:
        if v is not None and not (0.0 <= v <= 1.0):
            raise ValueError("La tasa de descuento debe estar entre 0.0 y 1.0")
        return v

class Product(ProductBase):
    id: str
