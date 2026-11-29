from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class ProductoCreate(BaseModel):
    sku: str = Field(..., min_length=1, max_length=50)
    nombre: str = Field(..., min_length=1, max_length=150)
    categoria_id: int = Field(..., gt=0)
    proveedor_id: int = Field(..., gt=0)
    precio_venta: Decimal = Field(..., gt=0, decimal_places=2)
    costo_unitario: Decimal = Field(..., gt=0, decimal_places=2)
    stock_minimo: int = Field(default=10, ge=0)
    activo: bool = True


class ProductoUpdate(BaseModel):
    sku: str | None = Field(default=None, min_length=1, max_length=50)
    nombre: str | None = Field(default=None, min_length=1, max_length=150)
    categoria_id: int | None = Field(default=None, gt=0)
    proveedor_id: int | None = Field(default=None, gt=0)
    precio_venta: Decimal | None = Field(default=None, gt=0, decimal_places=2)
    costo_unitario: Decimal | None = Field(default=None, gt=0, decimal_places=2)
    stock_minimo: int | None = Field(default=None, ge=0)
    activo: bool | None = None


class ProductoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sku: str
    nombre: str
    categoria_id: int
    proveedor_id: int
    precio_venta: Decimal
    costo_unitario: Decimal
    stock_minimo: int
    activo: bool
