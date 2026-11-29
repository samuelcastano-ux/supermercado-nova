from decimal import Decimal

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import (
    Categoria,
    DetalleVenta,
    Inventario,
    Producto,
    Proveedor,
    Sucursal,
    Venta,
)


def test_kpi_ventas_totales_y_ticket_promedio_manual(
    client: TestClient, db_session: Session
):
    sucursal = Sucursal(nombre="Nova KPI", ciudad="Medellín", activa=True)
    categoria = Categoria(nombre="Bebidas")
    proveedor = Proveedor(nombre="Prov KPI", email="kpi@example.com", activo=True)
    db_session.add_all([sucursal, categoria, proveedor])
    db_session.flush()

    producto = Producto(
        sku="KPI-001",
        nombre="Jugo",
        categoria_id=categoria.id,
        proveedor_id=proveedor.id,
        precio_venta=Decimal("2000.00"),
        costo_unitario=Decimal("1000.00"),
        stock_minimo=5,
        activo=True,
    )
    db_session.add(producto)
    db_session.flush()

    db_session.add(Inventario(sucursal_id=sucursal.id, producto_id=producto.id, cantidad=50))

    v1 = Venta(sucursal_id=sucursal.id, total=Decimal("4000.00"), estado="completada")
    v2 = Venta(sucursal_id=sucursal.id, total=Decimal("6000.00"), estado="completada")
    db_session.add_all([v1, v2])
    db_session.flush()

    db_session.add_all(
        [
            DetalleVenta(
                venta_id=v1.id,
                producto_id=producto.id,
                cantidad=2,
                precio_unitario=Decimal("2000.00"),
                costo_unitario=Decimal("1000.00"),
            ),
            DetalleVenta(
                venta_id=v2.id,
                producto_id=producto.id,
                cantidad=3,
                precio_unitario=Decimal("2000.00"),
                costo_unitario=Decimal("1000.00"),
            ),
        ]
    )
    db_session.commit()

    resp = client.get("/kpi/resumen")
    assert resp.status_code == 200
    kpis = {k["nombre"]: k for k in resp.json()["kpis"]}

    assert Decimal(str(kpis["Ventas totales"]["valor"])) == Decimal("10000.00")
    assert Decimal(str(kpis["Ticket promedio"]["valor"])) == Decimal("5000.00")


def test_kpi_ticket_promedio_sin_ventas_devuelve_cero(client: TestClient):
    resp = client.get("/kpi/resumen")
    assert resp.status_code == 200
    kpis = {k["nombre"]: k for k in resp.json()["kpis"]}
    assert Decimal(str(kpis["Ticket promedio"]["valor"])) == Decimal("0.00")


def test_kpi_nivel_agotamiento_global_y_por_sucursal(
    client: TestClient, db_session: Session
):
    s1 = Sucursal(nombre="Sucursal 1", ciudad="Medellín", activa=True)
    s2 = Sucursal(nombre="Sucursal 2", ciudad="Medellín", activa=True)
    cat = Categoria(nombre="General")
    prov = Proveedor(nombre="Prov Agot", email="agot@example.com", activo=True)
    db_session.add_all([s1, s2, cat, prov])
    db_session.flush()

    p1 = Producto(
        sku="AGOT-1",
        nombre="Prod 1",
        categoria_id=cat.id,
        proveedor_id=prov.id,
        precio_venta=Decimal("1000.00"),
        costo_unitario=Decimal("500.00"),
        stock_minimo=5,
        activo=True,
    )
    p2 = Producto(
        sku="AGOT-2",
        nombre="Prod 2",
        categoria_id=cat.id,
        proveedor_id=prov.id,
        precio_venta=Decimal("1000.00"),
        costo_unitario=Decimal("500.00"),
        stock_minimo=5,
        activo=True,
    )
    db_session.add_all([p1, p2])
    db_session.flush()

    # 4 pares activos: s1-p1=0, s1-p2=10, s2-p1=5, s2-p2=10 -> global 1/4 = 25%
    # En s1: 1 producto agotado de 2 activos = 50%
    db_session.add_all(
        [
            Inventario(sucursal_id=s1.id, producto_id=p1.id, cantidad=0),
            Inventario(sucursal_id=s1.id, producto_id=p2.id, cantidad=10),
            Inventario(sucursal_id=s2.id, producto_id=p1.id, cantidad=5),
            Inventario(sucursal_id=s2.id, producto_id=p2.id, cantidad=10),
        ]
    )
    db_session.commit()

    resp_global = client.get("/kpi/resumen")
    assert resp_global.status_code == 200
    kpis_global = {k["nombre"]: k for k in resp_global.json()["kpis"]}
    assert Decimal(str(kpis_global["Nivel de agotamiento"]["valor"])) == Decimal("25.00")

    resp_s1 = client.get(f"/kpi/resumen?sucursal_id={s1.id}")
    assert resp_s1.status_code == 200
    kpis_s1 = {k["nombre"]: k for k in resp_s1.json()["kpis"]}
    assert Decimal(str(kpis_s1["Nivel de agotamiento"]["valor"])) == Decimal("50.00")


def test_kpi_productos_baja_rotacion(client: TestClient, db_session: Session):
    sucursal = Sucursal(nombre="Nova Rotación", ciudad="Medellín", activa=True)
    cat = Categoria(nombre="Rotación")
    prov = Proveedor(nombre="Prov Rot", email="rot@example.com", activo=True)
    db_session.add_all([sucursal, cat, prov])
    db_session.flush()

    p_9 = Producto(
        sku="ROT-09",
        nombre="Prod 9",
        categoria_id=cat.id,
        proveedor_id=prov.id,
        precio_venta=Decimal("1000.00"),
        costo_unitario=Decimal("500.00"),
        stock_minimo=5,
        activo=True,
    )
    p_10 = Producto(
        sku="ROT-10",
        nombre="Prod 10",
        categoria_id=cat.id,
        proveedor_id=prov.id,
        precio_venta=Decimal("1000.00"),
        costo_unitario=Decimal("500.00"),
        stock_minimo=5,
        activo=True,
    )
    p_0 = Producto(
        sku="ROT-00",
        nombre="Prod 0",
        categoria_id=cat.id,
        proveedor_id=prov.id,
        precio_venta=Decimal("1000.00"),
        costo_unitario=Decimal("500.00"),
        stock_minimo=5,
        activo=True,
    )
    p_inactivo = Producto(
        sku="ROT-INAC",
        nombre="Prod Inactivo",
        categoria_id=cat.id,
        proveedor_id=prov.id,
        precio_venta=Decimal("1000.00"),
        costo_unitario=Decimal("500.00"),
        stock_minimo=5,
        activo=False,
    )
    db_session.add_all([p_9, p_10, p_0, p_inactivo])
    db_session.flush()

    venta = Venta(sucursal_id=sucursal.id, total=Decimal("19000.00"), estado="completada")
    db_session.add(venta)
    db_session.flush()

    db_session.add_all(
        [
            DetalleVenta(
                venta_id=venta.id,
                producto_id=p_9.id,
                cantidad=9,
                precio_unitario=Decimal("1000.00"),
                costo_unitario=Decimal("500.00"),
            ),
            DetalleVenta(
                venta_id=venta.id,
                producto_id=p_10.id,
                cantidad=10,
                precio_unitario=Decimal("1000.00"),
                costo_unitario=Decimal("500.00"),
            ),
        ]
    )
    db_session.commit()

    resp = client.get("/kpi/resumen")
    assert resp.status_code == 200
    kpis = {k["nombre"]: k for k in resp.json()["kpis"]}
    assert Decimal(str(kpis["Productos de baja rotación"]["valor"])) == Decimal("2")
