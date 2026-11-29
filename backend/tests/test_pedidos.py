from datetime import datetime, timedelta, timezone
from decimal import Decimal

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import (
    Categoria,
    Inventario,
    MovimientoInventario,
    Producto,
    Proveedor,
    Sucursal,
)


def _crear_datos_pedido(db: Session):
    sucursal = Sucursal(nombre="Nova Pedidos", ciudad="Medellín", activa=True)
    categoria = Categoria(nombre="Abarrotes")
    prov1 = Proveedor(nombre="Proveedor Uno", email="uno@example.com", activo=True)
    prov2 = Proveedor(nombre="Proveedor Dos", email="dos@example.com", activo=True)
    db.add_all([sucursal, categoria, prov1, prov2])
    db.flush()

    prod1 = Producto(
        sku="PED-001",
        nombre="Arroz",
        categoria_id=categoria.id,
        proveedor_id=prov1.id,
        precio_venta=Decimal("4000.00"),
        costo_unitario=Decimal("2800.00"),
        stock_minimo=5,
        activo=True,
    )
    prod2 = Producto(
        sku="PED-002",
        nombre="Aceite",
        categoria_id=categoria.id,
        proveedor_id=prov2.id,
        precio_venta=Decimal("9000.00"),
        costo_unitario=Decimal("6500.00"),
        stock_minimo=5,
        activo=True,
    )
    db.add_all([prod1, prod2])
    db.commit()
    return sucursal, prov1, prov2, prod1, prod2


def test_recibir_pedido_aumenta_inventario_y_registra_reposicion(
    client: TestClient, db_session: Session
):
    sucursal, prov1, _, prod1, _ = _crear_datos_pedido(db_session)
    fecha_esp = (datetime.now(timezone.utc) + timedelta(days=2)).isoformat()

    crear_resp = client.post(
        "/pedidos",
        json={
            "proveedor_id": prov1.id,
            "sucursal_id": sucursal.id,
            "fecha_esperada": fecha_esp,
            "items": [{"producto_id": prod1.id, "cantidad": 20}],
        },
    )
    assert crear_resp.status_code == 201
    pedido_id = crear_resp.json()["id"]

    recibir_resp = client.post(f"/pedidos/{pedido_id}/recibir")
    assert recibir_resp.status_code == 200
    assert recibir_resp.json()["estado"] == "entregado"

    inv = db_session.scalar(
        select(Inventario).where(
            Inventario.sucursal_id == sucursal.id,
            Inventario.producto_id == prod1.id,
        )
    )
    assert inv is not None
    assert inv.cantidad == 20

    mov = db_session.scalar(
        select(MovimientoInventario).where(MovimientoInventario.inventario_id == inv.id)
    )
    assert mov is not None
    assert mov.tipo == "reposicion"
    assert mov.cantidad == 20


def test_recibir_pedido_dos_veces_responde_409(client: TestClient, db_session: Session):
    sucursal, prov1, _, prod1, _ = _crear_datos_pedido(db_session)
    fecha_esp = (datetime.now(timezone.utc) + timedelta(days=2)).isoformat()

    crear_resp = client.post(
        "/pedidos",
        json={
            "proveedor_id": prov1.id,
            "sucursal_id": sucursal.id,
            "fecha_esperada": fecha_esp,
            "items": [{"producto_id": prod1.id, "cantidad": 10}],
        },
    )
    pedido_id = crear_resp.json()["id"]

    assert client.post(f"/pedidos/{pedido_id}/recibir").status_code == 200
    assert client.post(f"/pedidos/{pedido_id}/recibir").status_code == 409


def test_pedido_con_producto_de_otro_proveedor_responde_409(
    client: TestClient, db_session: Session
):
    sucursal, prov1, _, _, prod2 = _crear_datos_pedido(db_session)
    fecha_esp = (datetime.now(timezone.utc) + timedelta(days=2)).isoformat()

    resp = client.post(
        "/pedidos",
        json={
            "proveedor_id": prov1.id,
            "sucursal_id": sucursal.id,
            "fecha_esperada": fecha_esp,
            "items": [{"producto_id": prod2.id, "cantidad": 5}],
        },
    )
    assert resp.status_code == 409
    assert resp.json()["error"]["codigo"] == "PRODUCTO_PROVEEDOR_INCORRECTO"
