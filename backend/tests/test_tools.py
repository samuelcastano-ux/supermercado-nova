from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy.orm import Session

from app.ai import tools
from app.models import (
    Categoria,
    DetalleVenta,
    Inventario,
    Producto,
    Proveedor,
    Sucursal,
    Venta,
)
from app.services.kpi_service import obtener_resumen_kpi


def test_productos_bajo_minimo_calcula_brecha(db_session: Session):
    sucursal = Sucursal(nombre="Nova Tools", ciudad="Medellín", activa=True)
    cat = Categoria(nombre="Aseo")
    prov = Proveedor(nombre="Prov Tools", email="tools@example.com", activo=True)
    db_session.add_all([sucursal, cat, prov])
    db_session.flush()

    prod = Producto(
        sku="TOOL-001",
        nombre="Detergente",
        categoria_id=cat.id,
        proveedor_id=prov.id,
        precio_venta=Decimal("5000.00"),
        costo_unitario=Decimal("3000.00"),
        stock_minimo=10,
        activo=True,
    )
    db_session.add(prod)
    db_session.flush()

    db_session.add(Inventario(sucursal_id=sucursal.id, producto_id=prod.id, cantidad=3))
    db_session.commit()

    res = tools.productos_bajo_minimo(db_session, sucursal_id=sucursal.id)
    assert res["sin_datos"] is False
    assert len(res["items"]) == 1
    assert res["items"][0]["brecha"] == 7


def test_productos_baja_rotacion_coincide_con_kpi_service(db_session: Session):
    sucursal = Sucursal(nombre="Nova Rot", ciudad="Medellín", activa=True)
    cat = Categoria(nombre="Lácteos")
    prov = Proveedor(nombre="Prov Rot", email="rottools@example.com", activo=True)
    db_session.add_all([sucursal, cat, prov])
    db_session.flush()

    p_lento = Producto(
        sku="ROT-T1",
        nombre="Yogur",
        categoria_id=cat.id,
        proveedor_id=prov.id,
        precio_venta=Decimal("3000.00"),
        costo_unitario=Decimal("1800.00"),
        stock_minimo=5,
        activo=True,
    )
    p_rapido = Producto(
        sku="ROT-T2",
        nombre="Leche",
        categoria_id=cat.id,
        proveedor_id=prov.id,
        precio_venta=Decimal("4000.00"),
        costo_unitario=Decimal("2500.00"),
        stock_minimo=5,
        activo=True,
    )
    db_session.add_all([p_lento, p_rapido])
    db_session.flush()

    venta = Venta(sucursal_id=sucursal.id, total=Decimal("51000.00"), estado="completada")
    db_session.add(venta)
    db_session.flush()

    db_session.add_all(
        [
            DetalleVenta(
                venta_id=venta.id,
                producto_id=p_lento.id,
                cantidad=3,
                precio_unitario=Decimal("3000.00"),
                costo_unitario=Decimal("1800.00"),
            ),
            DetalleVenta(
                venta_id=venta.id,
                producto_id=p_rapido.id,
                cantidad=12,
                precio_unitario=Decimal("4000.00"),
                costo_unitario=Decimal("2500.00"),
            ),
        ]
    )
    db_session.commit()

    tool_res = tools.productos_baja_rotacion(db_session, dias=30)
    kpi_res = obtener_resumen_kpi(db_session)
    kpi_baja_rot = next(
        k for k in kpi_res.kpis if k.nombre == "Productos de baja rotación"
    )
    assert len(tool_res["items"]) == int(kpi_baja_rot.valor)
    assert tool_res["items"][0]["producto_id"] == p_lento.id


def test_tendencia_ventas_sin_ventas_devuelve_dias_cero(db_session: Session):
    """Un rango sin ventas devuelve dias_con_ventas = 0."""
    sucursal = Sucursal(nombre="Nova Tend0", ciudad="Medellín", activa=True)
    cat = Categoria(nombre="Frutas")
    prov = Proveedor(nombre="Prov Tend0", email="tend0@example.com", activo=True)
    db_session.add_all([sucursal, cat, prov])
    db_session.flush()

    prod = Producto(
        sku="TEND0-001",
        nombre="Manzana",
        categoria_id=cat.id,
        proveedor_id=prov.id,
        precio_venta=Decimal("2000.00"),
        costo_unitario=Decimal("1000.00"),
        stock_minimo=5,
        activo=True,
    )
    db_session.add(prod)
    db_session.flush()
    db_session.add(Inventario(sucursal_id=sucursal.id, producto_id=prod.id, cantidad=10))
    db_session.commit()

    hoy = date.today()
    desde = (hoy - timedelta(days=7)).isoformat()
    hasta = hoy.isoformat()
    res = tools.tendencia_ventas(db_session, producto_id=prod.id, desde=desde, hasta=hasta)
    assert res["dias_con_ventas"] == 0
    assert res["sin_datos_suficientes"] is True
    assert res["desde"] == desde
    assert res["hasta"] == hasta


def test_tendencia_ventas_venta_fuera_de_rango_no_cuenta(db_session: Session):
    """Una venta fuera del rango desde-hasta no incrementa dias_con_ventas."""
    sucursal = Sucursal(nombre="Nova TendRng", ciudad="Medellín", activa=True)
    cat = Categoria(nombre="Verduras")
    prov = Proveedor(nombre="Prov TendR", email="tendr@example.com", activo=True)
    db_session.add_all([sucursal, cat, prov])
    db_session.flush()

    prod = Producto(
        sku="TENDR-001",
        nombre="Tomate",
        categoria_id=cat.id,
        proveedor_id=prov.id,
        precio_venta=Decimal("3000.00"),
        costo_unitario=Decimal("1500.00"),
        stock_minimo=5,
        activo=True,
    )
    db_session.add(prod)
    db_session.flush()

    # Venta FUERA del rango (hace 20 días)
    hoy = date.today()
    fecha_fuera = datetime(
        hoy.year, hoy.month, hoy.day, 12, 0, 0, tzinfo=timezone.utc
    ) - timedelta(days=20)
    venta_fuera = Venta(
        sucursal_id=sucursal.id,
        total=Decimal("3000.00"),
        estado="completada",
        fecha=fecha_fuera.replace(tzinfo=None),
    )
    db_session.add(venta_fuera)
    db_session.flush()
    db_session.add(
        DetalleVenta(
            venta_id=venta_fuera.id,
            producto_id=prod.id,
            cantidad=5,
            precio_unitario=Decimal("3000.00"),
            costo_unitario=Decimal("1500.00"),
        )
    )
    db_session.commit()

    # Consultar un rango de los últimos 7 días (la venta está fuera)
    desde = (hoy - timedelta(days=7)).isoformat()
    hasta = hoy.isoformat()
    res = tools.tendencia_ventas(db_session, producto_id=prod.id, desde=desde, hasta=hasta)
    assert res["dias_con_ventas"] == 0
    assert res["sin_datos_suficientes"] is True
    assert res["desde"] == desde
    assert res["hasta"] == hasta
