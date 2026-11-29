from decimal import Decimal

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import (
    Categoria,
    DetalleVenta,
    Producto,
    Proveedor,
    Sucursal,
    Venta,
)


def test_reporte_ventas_csv_encabezado_y_filas(
    client: TestClient, db_session: Session
):
    sucursal = Sucursal(nombre="Nova CSV", ciudad="Medellín", activa=True)
    categoria = Categoria(nombre="Panadería")
    proveedor = Proveedor(nombre="Prov CSV", email="csv@example.com", activo=True)
    db_session.add_all([sucursal, categoria, proveedor])
    db_session.flush()

    producto = Producto(
        sku="CSV-001",
        nombre="Pan Integral",
        categoria_id=categoria.id,
        proveedor_id=proveedor.id,
        precio_venta=Decimal("3000.00"),
        costo_unitario=Decimal("1800.00"),
        stock_minimo=5,
        activo=True,
    )
    db_session.add(producto)
    db_session.flush()

    venta = Venta(sucursal_id=sucursal.id, total=Decimal("6000.00"), estado="completada")
    db_session.add(venta)
    db_session.flush()
    db_session.add(
        DetalleVenta(
            venta_id=venta.id,
            producto_id=producto.id,
            cantidad=2,
            precio_unitario=Decimal("3000.00"),
            costo_unitario=Decimal("1800.00"),
        )
    )
    db_session.commit()

    resp = client.get("/reportes/ventas.csv")
    assert resp.status_code == 200
    assert "text/csv" in resp.headers["content-type"]

    contenido = resp.content.decode("utf-8-sig").strip().splitlines()
    assert len(contenido) == 2
    assert (
        contenido[0]
        == "venta_id;fecha;sucursal;cliente;producto;cantidad;precio_unitario;subtotal;estado"
    )
    fila = contenido[1].split(";")
    assert fila[0] == str(venta.id)
    assert fila[2] == "Nova CSV"
    assert fila[3] == "Consumidor final"
    assert fila[4] == "Pan Integral"
    assert fila[5] == "2"
    assert fila[6] == "3000,00"
    assert fila[7] == "6000,00"
    assert fila[8] == "completada"
