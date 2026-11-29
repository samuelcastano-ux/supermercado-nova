from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PedidoItemCreate(BaseModel):
    producto_id: int = Field(..., gt=0)
    cantidad: int = Field(..., gt=0)


class PedidoCreate(BaseModel):
    proveedor_id: int = Field(..., gt=0)
    sucursal_id: int = Field(..., gt=0)
    fecha_esperada: datetime
    items: list[PedidoItemCreate] = Field(..., min_length=1)


class PedidoRecibirRequest(BaseModel):
    fecha_entrega_real: datetime | None = None


class DetallePedidoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    producto_id: int
    cantidad: int


class PedidoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    proveedor_id: int
    sucursal_id: int
    fecha_pedido: datetime
    fecha_esperada: datetime
    fecha_entrega_real: datetime | None
    estado: str
    detalles: list[DetallePedidoResponse]
