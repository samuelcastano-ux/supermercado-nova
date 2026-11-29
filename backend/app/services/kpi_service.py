from collections import defaultdict
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP
from zoneinfo import ZoneInfo

from sqlalchemy import and_, case, func, select
from sqlalchemy.orm import Session

from app.config import TIMEZONE, settings
from app.models import (
    DetalleVenta,
    Inventario,
    PedidoProveedor,
    Producto,
    Sucursal,
    Venta,
)
from app.schemas.kpi import (
    KpiItem,
    KpiPeriodo,
    KpiResumenResponse,
    VentasPorDiaItem,
    VentasPorSucursalItem,
)


def _round2(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def obtener_resumen_kpi(
    db: Session,
    desde: date | None = None,
    hasta: date | None = None,
    sucursal_id: int | None = None,
) -> KpiResumenResponse:
    tz_local = ZoneInfo(TIMEZONE)
    hoy = datetime.now(tz_local).date()
    fecha_hasta = hasta or hoy
    fecha_desde = desde or (fecha_hasta - timedelta(days=29))

    dt_desde = (
        datetime.combine(fecha_desde, time.min, tzinfo=tz_local)
        .astimezone(timezone.utc)
        .replace(tzinfo=None)
    )
    dt_hasta = (
        datetime.combine(fecha_hasta, time.max, tzinfo=tz_local)
        .astimezone(timezone.utc)
        .replace(tzinfo=None)
    )
    periodo = KpiPeriodo(desde=fecha_desde, hasta=fecha_hasta)

    # Filtro base de ventas completadas en el periodo
    filtros_venta = [
        Venta.estado == "completada",
        Venta.fecha >= dt_desde,
        Venta.fecha <= dt_hasta,
    ]
    if sucursal_id is not None:
        filtros_venta.append(Venta.sucursal_id == sucursal_id)

    # 1. Ventas totales y 2. Ticket promedio
    ventas_agg = db.execute(
        select(
            func.coalesce(func.sum(Venta.total), 0),
            func.count(Venta.id),
        ).where(*filtros_venta)
    ).one()
    ventas_totales = _round2(Decimal(str(ventas_agg[0])))
    num_ventas = int(ventas_agg[1])
    ticket_promedio = (
        _round2(ventas_totales / num_ventas) if num_ventas > 0 else Decimal("0.00")
    )

    # 3. Nivel de agotamiento (foto actual)
    total_activos = db.scalar(
        select(func.count(Producto.id)).where(Producto.activo.is_(True))
    ) or 0
    if sucursal_id is not None:
        agotados_sucursal = (
            db.scalar(
                select(func.count(func.distinct(Inventario.producto_id)))
                .join(Producto, Producto.id == Inventario.producto_id)
                .where(
                    Producto.activo.is_(True),
                    Inventario.sucursal_id == sucursal_id,
                    Inventario.cantidad == 0,
                )
            )
            or 0
        )
        nivel_agotamiento = (
            _round2(Decimal(agotados_sucursal) * Decimal("100") / Decimal(total_activos))
            if total_activos > 0
            else Decimal("0.00")
        )
        def_agotamiento = (
            "Foto actual (no depende del periodo): porcentaje de productos activos con "
            "inventario.cantidad = 0 en la sucursal consultada sobre el total de productos activos."
        )
        formula_agotamiento = (
            "productos_activos_sin_stock_en_sucursal / productos_activos * 100"
        )
    else:
        sucursales_activas = (
            db.scalar(select(func.count(Sucursal.id)).where(Sucursal.activa.is_(True))) or 0
        )
        total_pares_activos = total_activos * sucursales_activas
        pares_agotados = (
            db.scalar(
                select(func.count(Inventario.id))
                .join(Producto, Producto.id == Inventario.producto_id)
                .join(Sucursal, Sucursal.id == Inventario.sucursal_id)
                .where(
                    Producto.activo.is_(True),
                    Sucursal.activa.is_(True),
                    Inventario.cantidad == 0,
                )
            )
            or 0
        )
        nivel_agotamiento = (
            _round2(Decimal(pares_agotados) * Decimal("100") / Decimal(total_pares_activos))
            if total_pares_activos > 0
            else Decimal("0.00")
        )
        def_agotamiento = (
            "Foto actual (no depende del periodo): porcentaje de pares (producto activo, "
            "sucursal activa) con cantidad = 0 sobre el total de pares producto-sucursal activos."
        )
        formula_agotamiento = (
            "pares_producto_sucursal_activos_sin_stock / total_pares_producto_sucursal_activos * 100"
        )

    # 4. Productos de baja rotación (siempre últimos 30 días)
    rot_hasta_local = hoy
    rot_desde_local = rot_hasta_local - timedelta(days=29)
    rot_desde = (
        datetime.combine(rot_desde_local, time.min, tzinfo=tz_local)
        .astimezone(timezone.utc)
        .replace(tzinfo=None)
    )
    rot_hasta = (
        datetime.combine(rot_hasta_local, time.max, tzinfo=tz_local)
        .astimezone(timezone.utc)
        .replace(tzinfo=None)
    )
    venta_join_conds = [
        Venta.id == DetalleVenta.venta_id,
        Venta.estado == "completada",
        Venta.fecha >= rot_desde,
        Venta.fecha <= rot_hasta,
    ]
    if sucursal_id is not None:
        venta_join_conds.append(Venta.sucursal_id == sucursal_id)

    unidades_por_producto_subq = (
        select(
            Producto.id.label("producto_id"),
            func.coalesce(
                func.sum(case((Venta.id.is_not(None), DetalleVenta.cantidad), else_=0)),
                0,
            ).label("unidades_30d"),
        )
        .outerjoin(DetalleVenta, DetalleVenta.producto_id == Producto.id)
        .outerjoin(Venta, and_(*venta_join_conds))
        .where(Producto.activo.is_(True))
        .group_by(Producto.id)
        .having(
            func.coalesce(
                func.sum(case((Venta.id.is_not(None), DetalleVenta.cantidad), else_=0)),
                0,
            )
            < settings.UMBRAL_BAJA_ROTACION
        )
        .subquery()
    )
    baja_rotacion = (
        db.scalar(select(func.count()).select_from(unidades_por_producto_subq)) or 0
    )

    # 5. Margen bruto
    margen_agg = db.execute(
        select(
            func.coalesce(func.sum(DetalleVenta.precio_unitario * DetalleVenta.cantidad), 0),
            func.coalesce(func.sum(DetalleVenta.costo_unitario * DetalleVenta.cantidad), 0),
        )
        .join(Venta, Venta.id == DetalleVenta.venta_id)
        .where(*filtros_venta)
    ).one()
    ingresos_det = Decimal(str(margen_agg[0]))
    costos_det = Decimal(str(margen_agg[1]))
    margen_bruto = (
        _round2((ingresos_det - costos_det) * Decimal("100") / ingresos_det)
        if ingresos_det > 0
        else Decimal("0.00")
    )

    # 6. Cumplimiento de pedidos
    dt_hoy_fin = datetime.combine(hoy, time.max, tzinfo=timezone.utc)
    ped_filtros = [PedidoProveedor.fecha_esperada <= dt_hoy_fin]
    if sucursal_id is not None:
        ped_filtros.append(PedidoProveedor.sucursal_id == sucursal_id)

    pedidos_vencidos = (
        db.scalar(select(func.count(PedidoProveedor.id)).where(*ped_filtros)) or 0
    )
    if pedidos_vencidos > 0:
        pedidos_a_tiempo = (
            db.scalar(
                select(func.count(PedidoProveedor.id)).where(
                    *ped_filtros,
                    PedidoProveedor.estado == "entregado",
                    PedidoProveedor.fecha_entrega_real <= PedidoProveedor.fecha_esperada,
                )
            )
            or 0
        )
        cumplimiento = _round2(
            Decimal(pedidos_a_tiempo) * Decimal("100") / Decimal(pedidos_vencidos)
        )
        nota_cumplimiento = (
            "Porcentaje de pedidos con fecha esperada <= hoy que fueron entregados a tiempo."
        )
    else:
        cumplimiento = Decimal("100.00")
        nota_cumplimiento = (
            "No hay pedidos vencidos (fecha_esperada <= hoy); se asigna 100% por defecto."
        )

    # 7. Clientes recurrentes
    clientes_subq = (
        select(Venta.cliente_id)
        .where(*filtros_venta, Venta.cliente_id.is_not(None))
        .group_by(Venta.cliente_id)
        .having(func.count(Venta.id) > 1)
        .subquery()
    )
    clientes_recurrentes = db.scalar(select(func.count()).select_from(clientes_subq)) or 0

    kpis = [
        KpiItem(
            nombre="Ventas totales",
            definicion="Suma del total de ventas completadas en el periodo consultado.",
            formula="SUM(venta.total) WHERE estado = 'completada'",
            periodo=periodo,
            fuente=["venta"],
            valor=ventas_totales,
            unidad="moneda",
        ),
        KpiItem(
            nombre="Ticket promedio",
            definicion="Valor promedio por venta completada en el periodo (0 si no hay ventas).",
            formula="SUM(venta.total) / COUNT(venta.id)",
            periodo=periodo,
            fuente=["venta"],
            valor=ticket_promedio,
            unidad="moneda",
        ),
        KpiItem(
            nombre="Nivel de agotamiento",
            definicion=def_agotamiento,
            formula=formula_agotamiento,
            periodo=KpiPeriodo(desde=hoy, hasta=hoy),
            fuente=["inventario", "producto", "sucursal"],
            valor=nivel_agotamiento,
            unidad="%",
        ),
        KpiItem(
            nombre="Productos de baja rotación",
            definicion=(
                f"Número de productos activos con menos de {settings.UMBRAL_BAJA_ROTACION} "
                "unidades vendidas en los últimos 30 días (siempre últimos 30 días)."
            ),
            formula=f"COUNT(producto activo con unidades_30d < {settings.UMBRAL_BAJA_ROTACION})",
            periodo=KpiPeriodo(desde=rot_desde_local, hasta=rot_hasta_local),
            fuente=["producto", "detalle_venta", "venta"],
            valor=Decimal(baja_rotacion),
            unidad="productos",
        ),
        KpiItem(
            nombre="Margen bruto",
            definicion="Porcentaje de ganancia bruta sobre las ventas completadas del periodo.",
            formula="(SUM(precio_unitario * cantidad) - SUM(costo_unitario * cantidad)) / SUM(precio_unitario * cantidad) * 100",
            periodo=periodo,
            fuente=["detalle_venta", "venta"],
            valor=margen_bruto,
            unidad="%",
        ),
        KpiItem(
            nombre="Cumplimiento de pedidos",
            definicion=nota_cumplimiento,
            formula="pedidos_entregados_a_tiempo / pedidos_fecha_esperada_<=_hoy * 100",
            periodo=KpiPeriodo(desde=fecha_desde, hasta=hoy),
            fuente=["pedido_proveedor"],
            valor=cumplimiento,
            unidad="%",
        ),
        KpiItem(
            nombre="Clientes recurrentes",
            definicion="Cantidad de clientes con más de una venta completada en el periodo.",
            formula="COUNT(DISTINCT cliente_id HAVING COUNT(venta.id) > 1)",
            periodo=periodo,
            fuente=["venta"],
            valor=Decimal(clientes_recurrentes),
            unidad="clientes",
        ),
    ]

    # Ventas por sucursal
    por_sucursal_rows = db.execute(
        select(
            Sucursal.id,
            Sucursal.nombre,
            func.coalesce(func.sum(Venta.total), 0),
            func.count(Venta.id),
        )
        .join(Venta, Venta.sucursal_id == Sucursal.id)
        .where(*filtros_venta)
        .group_by(Sucursal.id, Sucursal.nombre)
        .order_by(Sucursal.id)
    ).all()
    ventas_por_sucursal = [
        VentasPorSucursalItem(
            sucursal_id=row[0],
            sucursal_nombre=row[1],
            total_ventas=_round2(Decimal(str(row[2]))),
            cantidad_ventas=int(row[3]),
        )
        for row in por_sucursal_rows
    ]

    # Ventas por día (convertidas a zona horaria local)
    ventas_fechas_rows = db.execute(
        select(Venta.fecha, Venta.total).where(*filtros_venta)
    ).all()
    por_dia_map: dict[date, list[Decimal]] = defaultdict(lambda: [Decimal("0.00"), Decimal("0")])
    for fecha_utc, total_v in ventas_fechas_rows:
        dt_utc = (
            fecha_utc
            if fecha_utc.tzinfo is not None
            else fecha_utc.replace(tzinfo=timezone.utc)
        )
        dia_local = dt_utc.astimezone(tz_local).date()
        por_dia_map[dia_local][0] += Decimal(str(total_v))
        por_dia_map[dia_local][1] += 1

    ventas_por_dia = [
        VentasPorDiaItem(
            fecha=dia,
            total_ventas=_round2(vals[0]),
            cantidad_ventas=int(vals[1]),
        )
        for dia, vals in sorted(por_dia_map.items())
    ]

    return KpiResumenResponse(
        kpis=kpis,
        ventas_por_sucursal=ventas_por_sucursal,
        ventas_por_dia=ventas_por_dia,
    )
