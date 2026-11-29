from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.errors import RecursoNoEncontradoError
from app.models import Inventario, MovimientoInventario, Producto, Sucursal
from app.schemas.inventario import (
    InventarioAjusteRequest,
    InventarioAjusteResponse,
    InventarioItemResponse,
)

router = APIRouter(prefix="/inventario", tags=["Inventario"])


@router.get("", response_model=list[InventarioItemResponse])
def consultar_inventario(
    sucursal_id: int | None = Query(default=None, gt=0),
    bajo_minimo: bool | None = Query(default=None),
    db: Session = Depends(get_db),
):
    stmt = (
        select(
            Inventario.id,
            Inventario.sucursal_id,
            Sucursal.nombre.label("sucursal_nombre"),
            Inventario.producto_id,
            Producto.sku.label("producto_sku"),
            Producto.nombre.label("producto_nombre"),
            Inventario.cantidad,
            Producto.stock_minimo,
        )
        .join(Sucursal, Sucursal.id == Inventario.sucursal_id)
        .join(Producto, Producto.id == Inventario.producto_id)
    )
    if sucursal_id is not None:
        stmt = stmt.where(Inventario.sucursal_id == sucursal_id)
    if bajo_minimo is True:
        stmt = stmt.where(Inventario.cantidad < Producto.stock_minimo)
    elif bajo_minimo is False:
        stmt = stmt.where(Inventario.cantidad >= Producto.stock_minimo)

    rows = db.execute(stmt.order_by(Inventario.sucursal_id, Inventario.producto_id)).all()
    return [
        InventarioItemResponse(
            id=r.id,
            sucursal_id=r.sucursal_id,
            sucursal_nombre=r.sucursal_nombre,
            producto_id=r.producto_id,
            producto_sku=r.producto_sku,
            producto_nombre=r.producto_nombre,
            cantidad=r.cantidad,
            stock_minimo=r.stock_minimo,
            bajo_minimo=r.cantidad < r.stock_minimo,
        )
        for r in rows
    ]


@router.patch("/{inventario_id}/ajuste", response_model=InventarioAjusteResponse)
def ajustar_inventario(
    inventario_id: int,
    data: InventarioAjusteRequest,
    db: Session = Depends(get_db),
):
    inv = db.scalar(
        select(Inventario).where(Inventario.id == inventario_id).with_for_update()
    )
    if inv is None:
        raise RecursoNoEncontradoError(f"Registro de inventario {inventario_id} no encontrado.")

    cantidad_anterior = inv.cantidad
    diferencia = data.cantidad_nueva - cantidad_anterior
    inv.cantidad = data.cantidad_nueva

    referencia_texto = f"AJUSTE: {data.motivo}"[:100]

    db.add(
        MovimientoInventario(
            inventario_id=inv.id,
            tipo="ajuste",
            cantidad=diferencia,
            referencia=referencia_texto,
        )
    )
    db.commit()

    return InventarioAjusteResponse(
        id=inv.id,
        sucursal_id=inv.sucursal_id,
        producto_id=inv.producto_id,
        cantidad_anterior=cantidad_anterior,
        cantidad_nueva=inv.cantidad,
        diferencia=diferencia,
        motivo=data.motivo,
    )
