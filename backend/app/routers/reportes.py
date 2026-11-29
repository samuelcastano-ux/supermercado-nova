import csv
import io
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Cliente, DetalleVenta, Producto, Sucursal, Venta

router = APIRouter(prefix="/reportes", tags=["Reportes"])


@router.get("/ventas.csv")
def exportar_ventas_csv(
    desde: date | None = Query(default=None),
    hasta: date | None = Query(default=None),
    sucursal_id: int | None = Query(default=None, gt=0),
    db: Session = Depends(get_db),
):
    hoy = datetime.now(timezone.utc).date()
    fecha_hasta = hasta or hoy
    fecha_desde = desde or (fecha_hasta - timedelta(days=29))

    dt_desde = datetime.combine(fecha_desde, time.min, tzinfo=timezone.utc)
    dt_hasta = datetime.combine(fecha_hasta, time.max, tzinfo=timezone.utc)

    stmt = (
        select(
            Venta.id.label("venta_id"),
            Venta.fecha,
            Sucursal.nombre.label("sucursal"),
            Cliente.nombre.label("cliente"),
            Producto.nombre.label("producto"),
            DetalleVenta.cantidad,
            DetalleVenta.precio_unitario,
            Venta.estado,
        )
        .join(DetalleVenta, DetalleVenta.venta_id == Venta.id)
        .join(Sucursal, Sucursal.id == Venta.sucursal_id)
        .join(Producto, Producto.id == DetalleVenta.producto_id)
        .outerjoin(Cliente, Cliente.id == Venta.cliente_id)
        .where(Venta.fecha >= dt_desde, Venta.fecha <= dt_hasta)
        .order_by(Venta.fecha.desc(), Venta.id.desc(), DetalleVenta.id.asc())
    )
    if sucursal_id is not None:
        stmt = stmt.where(Venta.sucursal_id == sucursal_id)

    rows = db.execute(stmt).all()

    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(
        [
            "venta_id",
            "fecha",
            "sucursal",
            "cliente",
            "producto",
            "cantidad",
            "precio_unitario",
            "subtotal",
            "estado",
        ]
    )
    for r in rows:
        subtotal = (Decimal(str(r.precio_unitario)) * r.cantidad).quantize(Decimal("0.01"))
        writer.writerow(
            [
                r.venta_id,
                r.fecha.isoformat(),
                r.sucursal,
                r.cliente or "Consumidor final",
                r.producto,
                r.cantidad,
                f"{Decimal(str(r.precio_unitario)):.2f}",
                f"{subtotal:.2f}",
                r.estado,
            ]
        )

    csv_bytes = buffer.getvalue().encode("utf-8-sig")
    return StreamingResponse(
        iter([csv_bytes]),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="ventas.csv"'},
    )
