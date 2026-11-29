from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class VentaItemCreate(BaseModel):
    producto_id: int = Field(..., gt=0)
    cantidad: int = Field(..., gt=0)


class VentaCreate(BaseModel):
    sucursal_id: int = Field(..., gt=0)
    cliente_id: int | None = Field(default=None, gt=0)
    items: list[VentaItemCreate] = Field(..., min_length=1)


class DetalleVentaResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    producto_id: int
    cantidad: int
    precio_unitario: Decimal
    costo_unitario: Decimal


class VentaResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sucursal_id: int
    cliente_id: int | None
    fecha: datetime
    total: Decimal
    estado: str
    detalles: list[DetalleVentaResponse]
