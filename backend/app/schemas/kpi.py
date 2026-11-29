from datetime import date
from decimal import Decimal

from pydantic import BaseModel


class KpiPeriodo(BaseModel):
    desde: date
    hasta: date


class KpiItem(BaseModel):
    nombre: str
    definicion: str
    formula: str
    periodo: KpiPeriodo
    fuente: list[str]
    valor: Decimal
    unidad: str


class VentasPorSucursalItem(BaseModel):
    sucursal_id: int
    sucursal_nombre: str
    total_ventas: Decimal
    cantidad_ventas: int


class VentasPorDiaItem(BaseModel):
    fecha: date
    total_ventas: Decimal
    cantidad_ventas: int


class KpiResumenResponse(BaseModel):
    kpis: list[KpiItem]
    ventas_por_sucursal: list[VentasPorSucursalItem]
    ventas_por_dia: list[VentasPorDiaItem]
