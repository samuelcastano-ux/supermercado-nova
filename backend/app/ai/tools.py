from collections import defaultdict
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from typing import Any
from zoneinfo import ZoneInfo

from sqlalchemy import and_, case, func, select
from sqlalchemy.orm import Session

from app.config import TIMEZONE, settings
from app.models import (
    DetalleVenta,
    Inventario,
    PedidoProveedor,
    Producto,
    Proveedor,
    Sucursal,
    Venta,
)
from app.services.kpi_service import obtener_resumen_kpi

MAX_FILAS = 50


def _rango_utc_desde_local(desde: date, hasta: date) -> tuple[datetime, datetime]:
    tz_local = ZoneInfo(TIMEZONE)
    dt_desde = (
        datetime.combine(desde, time.min, tzinfo=tz_local)
        .astimezone(timezone.utc)
        .replace(tzinfo=None)
    )
    dt_hasta = (
        datetime.combine(hasta, time.max, tzinfo=tz_local)
        .astimezone(timezone.utc)
        .replace(tzinfo=None)
    )
    return dt_desde, dt_hasta


def _parse_fecha(valor: str | None, default: date) -> date:
    if not valor:
        return default
    return date.fromisoformat(valor)


def consultar_stock(
    db: Session,
    sucursal_id: int | None = None,
    producto_id: int | None = None,
) -> dict[str, Any]:
    stmt = (
        select(
            Inventario.sucursal_id,
            Sucursal.nombre.label("sucursal"),
            Inventario.producto_id,
            Producto.sku,
            Producto.nombre.label("producto"),
            Inventario.cantidad,
            Producto.stock_minimo,
        )
        .join(Sucursal, Sucursal.id == Inventario.sucursal_id)
        .join(Producto, Producto.id == Inventario.producto_id)
        .where(Producto.activo.is_(True), Sucursal.activa.is_(True))
    )
    if sucursal_id is not None:
        stmt = stmt.where(Inventario.sucursal_id == sucursal_id)
    if producto_id is not None:
        stmt = stmt.where(Inventario.producto_id == producto_id)

    rows = db.execute(stmt.order_by(Inventario.sucursal_id, Inventario.producto_id).limit(MAX_FILAS)).all()
    items = [
        {
            "sucursal_id": r.sucursal_id,
            "sucursal": r.sucursal,
            "producto_id": r.producto_id,
            "sku": r.sku,
            "producto": r.producto,
            "cantidad": r.cantidad,
            "stock_minimo": r.stock_minimo,
        }
        for r in rows
    ]
    return {"items": items, "sin_datos": len(items) == 0}


def productos_bajo_minimo(
    db: Session,
    sucursal_id: int | None = None,
) -> dict[str, Any]:
    stmt = (
        select(
            Inventario.sucursal_id,
            Sucursal.nombre.label("sucursal"),
            Inventario.producto_id,
            Producto.sku,
            Producto.nombre.label("producto"),
            Inventario.cantidad,
            Producto.stock_minimo,
        )
        .join(Sucursal, Sucursal.id == Inventario.sucursal_id)
        .join(Producto, Producto.id == Inventario.producto_id)
        .where(
            Producto.activo.is_(True),
            Sucursal.activa.is_(True),
            Inventario.cantidad < Producto.stock_minimo,
        )
    )
    if sucursal_id is not None:
        stmt = stmt.where(Inventario.sucursal_id == sucursal_id)

    rows = db.execute(
        stmt.order_by((Producto.stock_minimo - Inventario.cantidad).desc()).limit(MAX_FILAS)
    ).all()
    items = [
        {
            "sucursal_id": r.sucursal_id,
            "sucursal": r.sucursal,
            "producto_id": r.producto_id,
            "sku": r.sku,
            "producto": r.producto,
            "cantidad": r.cantidad,
            "stock_minimo": r.stock_minimo,
            "brecha": r.stock_minimo - r.cantidad,
        }
        for r in rows
    ]
    return {"items": items, "sin_datos": len(items) == 0}


def productos_agotados(
    db: Session,
    sucursal_id: int | None = None,
) -> dict[str, Any]:
    stmt = (
        select(
            Inventario.sucursal_id,
            Sucursal.nombre.label("sucursal"),
            Inventario.producto_id,
            Producto.sku,
            Producto.nombre.label("producto"),
        )
        .join(Sucursal, Sucursal.id == Inventario.sucursal_id)
        .join(Producto, Producto.id == Inventario.producto_id)
        .where(
            Producto.activo.is_(True),
            Sucursal.activa.is_(True),
            Inventario.cantidad == 0,
        )
    )
    if sucursal_id is not None:
        stmt = stmt.where(Inventario.sucursal_id == sucursal_id)

    rows = db.execute(stmt.order_by(Inventario.sucursal_id, Inventario.producto_id).limit(MAX_FILAS)).all()
    items = [
        {
            "sucursal_id": r.sucursal_id,
            "sucursal": r.sucursal,
            "producto_id": r.producto_id,
            "sku": r.sku,
            "producto": r.producto,
            "cantidad": 0,
        }
        for r in rows
    ]
    return {"items": items, "sin_datos": len(items) == 0}


def productos_baja_rotacion(
    db: Session,
    dias: int = 30,
) -> dict[str, Any]:
    tz_local = ZoneInfo(TIMEZONE)
    hoy = datetime.now(tz_local).date()
    desde = hoy - timedelta(days=max(1, dias) - 1)
    dt_desde, dt_hasta = _rango_utc_desde_local(desde, hoy)

    unidades_expr = func.coalesce(
        func.sum(case((Venta.id.is_not(None), DetalleVenta.cantidad), else_=0)),
        0,
    )
    rows = db.execute(
        select(
            Producto.id,
            Producto.sku,
            Producto.nombre,
            unidades_expr.label("unidades_vendidas"),
        )
        .outerjoin(DetalleVenta, DetalleVenta.producto_id == Producto.id)
        .outerjoin(
            Venta,
            and_(
                Venta.id == DetalleVenta.venta_id,
                Venta.estado == "completada",
                Venta.fecha >= dt_desde,
                Venta.fecha <= dt_hasta,
            ),
        )
        .where(Producto.activo.is_(True))
        .group_by(Producto.id, Producto.sku, Producto.nombre)
        .having(unidades_expr < settings.UMBRAL_BAJA_ROTACION)
        .order_by(unidades_expr.asc(), Producto.id.asc())
        .limit(MAX_FILAS)
    ).all()

    items = [
        {
            "producto_id": r.id,
            "sku": r.sku,
            "nombre": r.nombre,
            "unidades_vendidas": int(r.unidades_vendidas),
            "umbral": settings.UMBRAL_BAJA_ROTACION,
        }
        for r in rows
    ]
    return {"items": items, "sin_datos": len(items) == 0, "dias": dias}


def ventas_por_producto(
    db: Session,
    desde: str | None = None,
    hasta: str | None = None,
    sucursal_id: int | None = None,
    limite: int = 10,
) -> dict[str, Any]:
    hoy = datetime.now(ZoneInfo(TIMEZONE)).date()
    fecha_hasta = _parse_fecha(hasta, hoy)
    fecha_desde = _parse_fecha(desde, fecha_hasta - timedelta(days=29))
    dt_desde, dt_hasta = _rango_utc_desde_local(fecha_desde, fecha_hasta)
    top_n = min(max(1, limite), MAX_FILAS)

    filtros = [
        Venta.estado == "completada",
        Venta.fecha >= dt_desde,
        Venta.fecha <= dt_hasta,
    ]
    if sucursal_id is not None:
        filtros.append(Venta.sucursal_id == sucursal_id)

    unidades_col = func.coalesce(func.sum(DetalleVenta.cantidad), 0)
    ingresos_col = func.coalesce(
        func.sum(DetalleVenta.precio_unitario * DetalleVenta.cantidad), 0
    )
    rows = db.execute(
        select(
            Producto.id,
            Producto.sku,
            Producto.nombre,
            unidades_col.label("unidades"),
            ingresos_col.label("ingresos"),
        )
        .join(DetalleVenta, DetalleVenta.producto_id == Producto.id)
        .join(Venta, Venta.id == DetalleVenta.venta_id)
        .where(*filtros)
        .group_by(Producto.id, Producto.sku, Producto.nombre)
        .order_by(ingresos_col.desc())
        .limit(top_n)
    ).all()

    items = [
        {
            "producto_id": r.id,
            "sku": r.sku,
            "nombre": r.nombre,
            "unidades": int(r.unidades),
            "ingresos": str(Decimal(str(r.ingresos)).quantize(Decimal("0.01"))),
        }
        for r in rows
    ]
    return {"items": items, "sin_datos": len(items) == 0}


def ventas_por_sucursal(
    db: Session,
    desde: str | None = None,
    hasta: str | None = None,
) -> dict[str, Any]:
    hoy = datetime.now(ZoneInfo(TIMEZONE)).date()
    fecha_hasta = _parse_fecha(hasta, hoy)
    fecha_desde = _parse_fecha(desde, fecha_hasta - timedelta(days=29))
    dt_desde, dt_hasta = _rango_utc_desde_local(fecha_desde, fecha_hasta)

    rows = db.execute(
        select(
            Sucursal.id,
            Sucursal.nombre,
            func.coalesce(func.sum(Venta.total), 0).label("total_ventas"),
            func.count(Venta.id).label("cantidad_ventas"),
        )
        .join(Venta, Venta.sucursal_id == Sucursal.id)
        .where(
            Venta.estado == "completada",
            Venta.fecha >= dt_desde,
            Venta.fecha <= dt_hasta,
        )
        .group_by(Sucursal.id, Sucursal.nombre)
        .order_by(func.sum(Venta.total).desc())
        .limit(MAX_FILAS)
    ).all()

    items = [
        {
            "sucursal_id": r.id,
            "sucursal": r.nombre,
            "total_ventas": str(Decimal(str(r.total_ventas)).quantize(Decimal("0.01"))),
            "cantidad_ventas": int(r.cantidad_ventas),
        }
        for r in rows
    ]
    return {"items": items, "sin_datos": len(items) == 0}


def tendencia_ventas(
    db: Session,
    producto_id: int,
    desde: str | None = None,
    hasta: str | None = None,
) -> dict[str, Any]:
    tz_local = ZoneInfo(TIMEZONE)
    hoy = datetime.now(tz_local).date()
    fecha_hasta = _parse_fecha(hasta, hoy)
    fecha_desde = _parse_fecha(desde, fecha_hasta - timedelta(days=59))
    dt_desde, dt_hasta = _rango_utc_desde_local(fecha_desde, fecha_hasta)
    dias_total = (fecha_hasta - fecha_desde).days + 1

    rows = db.execute(
        select(Venta.fecha, DetalleVenta.cantidad)
        .join(DetalleVenta, DetalleVenta.venta_id == Venta.id)
        .where(
            Venta.estado == "completada",
            DetalleVenta.producto_id == producto_id,
            Venta.fecha >= dt_desde,
            Venta.fecha <= dt_hasta,
        )
    ).all()

    por_dia: dict[date, int] = defaultdict(int)
    for fecha_utc, qty in rows:
        dt_utc = (
            fecha_utc
            if fecha_utc.tzinfo is not None
            else fecha_utc.replace(tzinfo=timezone.utc)
        )
        dia_local = dt_utc.astimezone(tz_local).date()
        por_dia[dia_local] += int(qty)

    dias_con_ventas = len(por_dia)
    desde_iso = fecha_desde.isoformat()
    hasta_iso = fecha_hasta.isoformat()

    mitad = fecha_desde + timedelta(days=dias_total // 2)
    primer_periodo = sum(q for d, q in por_dia.items() if d < mitad)
    segundo_periodo = sum(q for d, q in por_dia.items() if d >= mitad)

    if dias_con_ventas == 0:
        return {
            "producto_id": producto_id,
            "desde": desde_iso,
            "hasta": hasta_iso,
            "dias_con_ventas": 0,
            "unidades_primer_periodo": 0,
            "unidades_segundo_periodo": 0,
            "sin_datos": True,
            "sin_datos_suficientes": True,
        }

    if dias_con_ventas < 7:
        return {
            "producto_id": producto_id,
            "desde": desde_iso,
            "hasta": hasta_iso,
            "dias_con_ventas": dias_con_ventas,
            "unidades_primer_periodo": primer_periodo,
            "unidades_segundo_periodo": segundo_periodo,
            "sin_datos": False,
            "sin_datos_suficientes": True,
        }

    if primer_periodo == 0:
        variacion_pct = 100.0 if segundo_periodo > 0 else 0.0
    else:
        variacion_pct = round(((segundo_periodo - primer_periodo) / primer_periodo) * 100, 2)

    return {
        "producto_id": producto_id,
        "desde": desde_iso,
        "hasta": hasta_iso,
        "dias": dias_total,
        "dias_con_ventas": dias_con_ventas,
        "unidades_primer_periodo": primer_periodo,
        "unidades_segundo_periodo": segundo_periodo,
        "variacion_porcentaje": variacion_pct,
        "sin_datos": False,
        "sin_datos_suficientes": False,
    }


def pedidos_pendientes(
    db: Session,
    proveedor_id: int | None = None,
) -> dict[str, Any]:
    tz_local = ZoneInfo(TIMEZONE)
    hoy_local = datetime.now(tz_local).date()

    stmt = (
        select(
            PedidoProveedor.id,
            PedidoProveedor.proveedor_id,
            Proveedor.nombre.label("proveedor"),
            PedidoProveedor.sucursal_id,
            Sucursal.nombre.label("sucursal"),
            PedidoProveedor.fecha_pedido,
            PedidoProveedor.fecha_esperada,
        )
        .join(Proveedor, Proveedor.id == PedidoProveedor.proveedor_id)
        .join(Sucursal, Sucursal.id == PedidoProveedor.sucursal_id)
        .where(PedidoProveedor.estado == "pendiente")
    )
    if proveedor_id is not None:
        stmt = stmt.where(PedidoProveedor.proveedor_id == proveedor_id)

    rows = db.execute(stmt.order_by(PedidoProveedor.fecha_esperada.asc()).limit(MAX_FILAS)).all()
    items = []
    for r in rows:
        dt_esp = (
            r.fecha_esperada
            if r.fecha_esperada.tzinfo is not None
            else r.fecha_esperada.replace(tzinfo=timezone.utc)
        )
        fecha_esp_local = dt_esp.astimezone(tz_local).date()
        items.append(
            {
                "pedido_id": r.id,
                "proveedor_id": r.proveedor_id,
                "proveedor": r.proveedor,
                "sucursal_id": r.sucursal_id,
                "sucursal": r.sucursal,
                "fecha_esperada": fecha_esp_local.isoformat(),
                "vencido": fecha_esp_local < hoy_local,
            }
        )
    return {"items": items, "sin_datos": len(items) == 0}


def kpi_resumen(
    db: Session,
    desde: str | None = None,
    hasta: str | None = None,
    sucursal_id: int | None = None,
) -> dict[str, Any]:
    fecha_desde = date.fromisoformat(desde) if desde else None
    fecha_hasta = date.fromisoformat(hasta) if hasta else None
    resumen = obtener_resumen_kpi(
        db, desde=fecha_desde, hasta=fecha_hasta, sucursal_id=sucursal_id
    )
    return resumen.model_dump(mode="json")
