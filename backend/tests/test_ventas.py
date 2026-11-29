from decimal import Decimal

from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import (
    Categoria,
    Inventario,
    MovimientoInventario,
    Producto,
    Proveedor,
    Sucursal,
    Venta,
)


def _crear_datos_base(db: Session, stock: int = 10, activo: bool = True):
    sucursal = Sucursal(nombre="Nova Test", ciudad="Medellín", activa=True)
    categoria = Categoria(nombre="Lácteos")
    proveedor = Proveedor(nombre="Prov Test", email="prov@example.com", activo=True)
    db.add_all([sucursal, categoria, proveedor])
    db.flush()

    producto = Producto(
        sku="TEST-001",
        nombre="Leche Test",
        categoria_id=categoria.id,
        proveedor_id=proveedor.id,
        precio_venta=Decimal("5000.00"),
        costo_unitario=Decimal("3500.00"),
        stock_minimo=5,
        activo=activo,
    )
    db.add(producto)
    db.flush()

    inventario = Inventario(
        sucursal_id=sucursal.id,
        producto_id=producto.id,
        cantidad=stock,
    )
    db.add(inventario)
    db.commit()
    return sucursal, producto, inventario


def test_venta_exitosa_descuenta_stock_y_crea_movimientos(
    client: TestClient, db_session: Session
):
    sucursal, producto, inventario = _crear_datos_base(db_session, stock=10)

    resp = client.post(
        "/ventas",
        json={
            "sucursal_id": sucursal.id,
            "items": [{"producto_id": producto.id, "cantidad": 3}],
        },
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["estado"] == "completada"
    assert Decimal(data["total"]) == Decimal("15000.00")
    assert len(data["detalles"]) == 1

    db_session.refresh(inventario)
    assert inventario.cantidad == 7

    mov = db_session.scalar(
        select(MovimientoInventario).where(MovimientoInventario.inventario_id == inventario.id)
    )
    assert mov is not None
    assert mov.tipo == "venta"
    assert mov.cantidad == -3


def test_stock_insuficiente_responde_409_y_no_modifica_bd(
    client: TestClient, db_session: Session
):
    sucursal, producto, inventario = _crear_datos_base(db_session, stock=2)

    resp = client.post(
        "/ventas",
        json={
            "sucursal_id": sucursal.id,
            "items": [{"producto_id": producto.id, "cantidad": 5}],
        },
    )
    assert resp.status_code == 409
    assert resp.json()["error"]["codigo"] == "STOCK_INSUFICIENTE"

    db_session.refresh(inventario)
    assert inventario.cantidad == 2
    assert db_session.scalar(select(func.count(Venta.id))) == 0


def test_producto_inactivo_responde_409(client: TestClient, db_session: Session):
    sucursal, producto, _ = _crear_datos_base(db_session, stock=10, activo=False)

    resp = client.post(
        "/ventas",
        json={
            "sucursal_id": sucursal.id,
            "items": [{"producto_id": producto.id, "cantidad": 1}],
        },
    )
    assert resp.status_code == 409
    assert resp.json()["error"]["codigo"] == "PRODUCTO_INACTIVO"


def test_anulacion_restaura_stock_y_doble_anulacion_responde_409(
    client: TestClient, db_session: Session
):
    sucursal, producto, inventario = _crear_datos_base(db_session, stock=10)

    crear_resp = client.post(
        "/ventas",
        json={
            "sucursal_id": sucursal.id,
            "items": [{"producto_id": producto.id, "cantidad": 4}],
        },
    )
    assert crear_resp.status_code == 201
    venta_id = crear_resp.json()["id"]

    anular_resp = client.post(f"/ventas/{venta_id}/anular")
    assert anular_resp.status_code == 200
    assert anular_resp.json()["estado"] == "anulada"

    db_session.refresh(inventario)
    assert inventario.cantidad == 10

    segunda_anulacion = client.post(f"/ventas/{venta_id}/anular")
    assert segunda_anulacion.status_code == 409


def test_dos_items_mismo_producto_se_suman_antes_de_validar(
    client: TestClient, db_session: Session
):
    sucursal, producto, inventario = _crear_datos_base(db_session, stock=5)

    resp = client.post(
        "/ventas",
        json={
            "sucursal_id": sucursal.id,
            "items": [
                {"producto_id": producto.id, "cantidad": 3},
                {"producto_id": producto.id, "cantidad": 3},
            ],
        },
    )
    assert resp.status_code == 409
    assert resp.json()["error"]["codigo"] == "STOCK_INSUFICIENTE"

    db_session.refresh(inventario)
    assert inventario.cantidad == 5
