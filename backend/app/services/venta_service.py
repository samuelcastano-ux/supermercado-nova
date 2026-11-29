import logging
from collections import defaultdict
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.errors import RecursoNoEncontradoError, ReglaNegocioError, StockInsuficienteError
from app.models import (
    Cliente,
    DetalleVenta,
    Inventario,
    MovimientoInventario,
    Producto,
    Sucursal,
    Venta,
)
from app.schemas.venta import VentaCreate

logger = logging.getLogger("supermercado_nova.ventas")


def registrar_venta(db: Session, data: VentaCreate) -> Venta:
    sucursal = db.get(Sucursal, data.sucursal_id)
    if sucursal is None:
        raise RecursoNoEncontradoError(f"Sucursal {data.sucursal_id} no encontrada.")
    if not sucursal.activa:
        raise ReglaNegocioError(
            f"La sucursal '{sucursal.nombre}' está inactiva.",
            codigo="SUCURSAL_INACTIVA",
        )

    if data.cliente_id is not None:
        cliente = db.get(Cliente, data.cliente_id)
        if cliente is None:
            raise RecursoNoEncontradoError(f"Cliente {data.cliente_id} no encontrado.")

    cantidades_por_producto: dict[int, int] = defaultdict(int)
    for item in data.items:
        cantidades_por_producto[item.producto_id] += item.cantidad

    producto_ids = sorted(cantidades_por_producto.keys())
    productos = db.scalars(select(Producto).where(Producto.id.in_(producto_ids))).all()
    productos_map = {p.id: p for p in productos}

    for pid in producto_ids:
        prod = productos_map.get(pid)
        if prod is None:
            raise RecursoNoEncontradoError(f"Producto {pid} no encontrado.")
        if not prod.activo:
            raise ReglaNegocioError(
                f"El producto '{prod.nombre}' está inactivo.",
                codigo="PRODUCTO_INACTIVO",
            )

    inventarios = db.scalars(
        select(Inventario)
        .where(
            Inventario.sucursal_id == data.sucursal_id,
            Inventario.producto_id.in_(producto_ids),
        )
        .with_for_update()
    ).all()
    inv_map = {inv.producto_id: inv for inv in inventarios}

    faltantes = []
    for pid in producto_ids:
        requerido = cantidades_por_producto[pid]
        inv = inv_map.get(pid)
        disponible = inv.cantidad if inv is not None else 0
        if disponible < requerido:
            faltantes.append(
                {
                    "producto_id": pid,
                    "producto_nombre": productos_map[pid].nombre,
                    "solicitado": requerido,
                    "disponible": disponible,
                }
            )

    if faltantes:
        partes_mensaje = [
            f"Stock insuficiente de {f['producto_nombre']}: disponible {f['disponible']}, solicitado {f['solicitado']}"
            for f in faltantes
        ]
        mensaje_error = "; ".join(partes_mensaje)
        raise StockInsuficienteError(mensaje=mensaje_error, detalle=faltantes)

    total = Decimal("0.00")
    venta = Venta(
        sucursal_id=data.sucursal_id,
        cliente_id=data.cliente_id,
        total=Decimal("0.00"),
        estado="completada",
    )
    db.add(venta)
    db.flush()

    for pid in producto_ids:
        prod = productos_map[pid]
        qty = cantidades_por_producto[pid]
        subtotal = (prod.precio_venta * qty).quantize(Decimal("0.01"))
        total += subtotal

        db.add(
            DetalleVenta(
                venta_id=venta.id,
                producto_id=pid,
                cantidad=qty,
                precio_unitario=prod.precio_venta,
                costo_unitario=prod.costo_unitario,
            )
        )

        inv = inv_map[pid]
        inv.cantidad -= qty

        db.add(
            MovimientoInventario(
                inventario_id=inv.id,
                tipo="venta",
                cantidad=-qty,
                referencia=f"VENTA-{venta.id}",
            )
        )

    venta.total = total
    db.commit()

    venta_completa = db.scalar(
        select(Venta).options(selectinload(Venta.detalles)).where(Venta.id == venta.id)
    )
    logger.info("Venta registrada: id=%s sucursal_id=%s", venta.id, venta.sucursal_id)
    return venta_completa  # type: ignore[return-value]


def anular_venta(db: Session, venta_id: int) -> Venta:
    venta = db.scalar(
        select(Venta).options(selectinload(Venta.detalles)).where(Venta.id == venta_id)
    )
    if venta is None:
        raise RecursoNoEncontradoError(f"Venta {venta_id} no encontrada.")
    if venta.estado != "completada":
        raise ReglaNegocioError(
            f"La venta {venta_id} ya se encuentra anulada.",
            codigo="VENTA_YA_ANULADA",
        )

    producto_ids = sorted({d.producto_id for d in venta.detalles})
    inventarios = db.scalars(
        select(Inventario)
        .where(
            Inventario.sucursal_id == venta.sucursal_id,
            Inventario.producto_id.in_(producto_ids),
        )
        .with_for_update()
    ).all()
    inv_map = {inv.producto_id: inv for inv in inventarios}

    for detalle in venta.detalles:
        inv = inv_map.get(detalle.producto_id)
        if inv is None:
            inv = Inventario(
                sucursal_id=venta.sucursal_id,
                producto_id=detalle.producto_id,
                cantidad=0,
            )
            db.add(inv)
            db.flush()
            inv_map[detalle.producto_id] = inv

        inv.cantidad += detalle.cantidad
        db.add(
            MovimientoInventario(
                inventario_id=inv.id,
                tipo="ajuste",
                cantidad=detalle.cantidad,
                referencia=f"ANULACION-{venta.id}",
            )
        )

    venta.estado = "anulada"
    db.commit()
    db.refresh(venta)
    logger.info("Venta anulada: id=%s", venta.id)
    return venta
