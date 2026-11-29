import logging
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.config import TIMEZONE

from app.errors import RecursoNoEncontradoError, ReglaNegocioError
from app.models import (
    DetallePedido,
    Inventario,
    MovimientoInventario,
    PedidoProveedor,
    Producto,
    Proveedor,
    Sucursal,
)
from app.schemas.pedido import PedidoCreate

logger = logging.getLogger("supermercado_nova.pedidos")


def crear_pedido(db: Session, data: PedidoCreate) -> PedidoProveedor:
    proveedor = db.get(Proveedor, data.proveedor_id)
    if proveedor is None:
        raise RecursoNoEncontradoError(f"Proveedor {data.proveedor_id} no encontrado.")
    if not proveedor.activo:
        raise ReglaNegocioError(
            f"El proveedor '{proveedor.nombre}' está inactivo.",
            codigo="PROVEEDOR_INACTIVO",
        )

    sucursal = db.get(Sucursal, data.sucursal_id)
    if sucursal is None:
        raise RecursoNoEncontradoError(f"Sucursal {data.sucursal_id} no encontrada.")
    if not sucursal.activa:
        raise ReglaNegocioError(
            f"La sucursal '{sucursal.nombre}' está inactiva.",
            codigo="SUCURSAL_INACTIVA",
        )

    ahora = datetime.now(timezone.utc)
    hoy_local = datetime.now(ZoneInfo(TIMEZONE)).date()
    fecha_esp = (
        data.fecha_esperada
        if data.fecha_esperada.tzinfo is not None
        else data.fecha_esperada.replace(tzinfo=timezone.utc)
    )
    if fecha_esp.astimezone(ZoneInfo(TIMEZONE)).date() < hoy_local:
        raise ReglaNegocioError(
            "La fecha esperada debe ser igual o posterior a la fecha del pedido.",
            codigo="FECHA_ESPERADA_INVALIDA",
        )

    producto_ids = [item.producto_id for item in data.items]
    productos = db.scalars(select(Producto).where(Producto.id.in_(producto_ids))).all()
    productos_map = {p.id: p for p in productos}

    for item in data.items:
        prod = productos_map.get(item.producto_id)
        if prod is None:
            raise RecursoNoEncontradoError(f"Producto {item.producto_id} no encontrado.")
        if not prod.activo:
            raise ReglaNegocioError(
                f"El producto '{prod.nombre}' está inactivo.",
                codigo="PRODUCTO_INACTIVO",
            )
        if prod.proveedor_id != data.proveedor_id:
            raise ReglaNegocioError(
                f"El producto '{prod.nombre}' no pertenece al proveedor {data.proveedor_id}.",
                codigo="PRODUCTO_PROVEEDOR_INCORRECTO",
            )

    pedido = PedidoProveedor(
        proveedor_id=data.proveedor_id,
        sucursal_id=data.sucursal_id,
        fecha_pedido=ahora,
        fecha_esperada=fecha_esp,
        estado="pendiente",
    )
    db.add(pedido)
    db.flush()

    for item in data.items:
        db.add(
            DetallePedido(
                pedido_id=pedido.id,
                producto_id=item.producto_id,
                cantidad=item.cantidad,
            )
        )

    db.commit()
    pedido_completo = db.scalar(
        select(PedidoProveedor)
        .options(selectinload(PedidoProveedor.detalles))
        .where(PedidoProveedor.id == pedido.id)
    )
    logger.info("Pedido creado: id=%s proveedor_id=%s", pedido.id, pedido.proveedor_id)
    return pedido_completo  # type: ignore[return-value]


def recibir_pedido(
    db: Session,
    pedido_id: int,
    fecha_entrega_real: datetime | None = None,
) -> PedidoProveedor:
    pedido = db.scalar(
        select(PedidoProveedor)
        .options(selectinload(PedidoProveedor.detalles))
        .where(PedidoProveedor.id == pedido_id)
    )
    if pedido is None:
        raise RecursoNoEncontradoError(f"Pedido {pedido_id} no encontrado.")
    if pedido.estado != "pendiente":
        raise ReglaNegocioError(
            f"El pedido {pedido_id} no está en estado pendiente (estado actual: {pedido.estado}).",
            codigo="PEDIDO_NO_PENDIENTE",
        )

    ahora = datetime.now(timezone.utc)
    hoy_local = datetime.now(ZoneInfo(TIMEZONE)).date()
    if fecha_entrega_real is not None:
        fecha_entrega = (
            fecha_entrega_real
            if fecha_entrega_real.tzinfo is not None
            else fecha_entrega_real.replace(tzinfo=timezone.utc)
        )
        if fecha_entrega.astimezone(ZoneInfo(TIMEZONE)).date() > hoy_local:
            raise ReglaNegocioError(
                "La fecha de entrega real no puede ser futura.",
                codigo="FECHA_ENTREGA_FUTURA",
            )
    else:
        fecha_entrega = ahora

    pedido.estado = "entregado"
    pedido.fecha_entrega_real = fecha_entrega

    for detalle in pedido.detalles:
        inv = db.scalar(
            select(Inventario)
            .where(
                Inventario.sucursal_id == pedido.sucursal_id,
                Inventario.producto_id == detalle.producto_id,
            )
            .with_for_update()
        )
        if inv is None:
            inv = Inventario(
                sucursal_id=pedido.sucursal_id,
                producto_id=detalle.producto_id,
                cantidad=0,
            )
            db.add(inv)
            db.flush()

        inv.cantidad += detalle.cantidad
        db.add(
            MovimientoInventario(
                inventario_id=inv.id,
                tipo="reposicion",
                cantidad=detalle.cantidad,
                referencia=f"PEDIDO-{pedido.id}",
            )
        )

    db.commit()
    db.refresh(pedido)
    logger.info("Pedido recibido: id=%s", pedido.id)
    return pedido


def cancelar_pedido(db: Session, pedido_id: int) -> PedidoProveedor:
    pedido = db.scalar(
        select(PedidoProveedor)
        .options(selectinload(PedidoProveedor.detalles))
        .where(PedidoProveedor.id == pedido_id)
    )
    if pedido is None:
        raise RecursoNoEncontradoError(f"Pedido {pedido_id} no encontrado.")
    if pedido.estado != "pendiente":
        raise ReglaNegocioError(
            f"El pedido {pedido_id} no está en estado pendiente (estado actual: {pedido.estado}).",
            codigo="PEDIDO_NO_PENDIENTE",
        )

    pedido.estado = "cancelado"
    db.commit()
    db.refresh(pedido)
    logger.info("Pedido cancelado: id=%s", pedido.id)
    return pedido
