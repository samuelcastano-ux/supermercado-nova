from pydantic import BaseModel, ConfigDict, Field


class InventarioItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sucursal_id: int
    sucursal_nombre: str
    producto_id: int
    producto_sku: str
    producto_nombre: str
    cantidad: int
    stock_minimo: int
    bajo_minimo: bool


class InventarioAjusteRequest(BaseModel):
    cantidad_nueva: int = Field(..., ge=0)
    motivo: str = Field(..., min_length=1, max_length=100)


class InventarioAjusteResponse(BaseModel):
    id: int
    sucursal_id: int
    producto_id: int
    cantidad_anterior: int
    cantidad_nueva: int
    diferencia: int
    motivo: str
