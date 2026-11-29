from datetime import date, timedelta
from decimal import Decimal
import re
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import (
    AgenteLog,
    Categoria,
    DetalleVenta,
    Inventario,
    Producto,
    Proveedor,
    Sucursal,
    Venta,
)
from app.services.kpi_service import obtener_resumen_kpi
from app.services.llm_client import GeminiLLMClient


def _fake_llm(texto: str = "Resumen generado por IA.") -> GeminiLLMClient:
    class FakeModels:
        def generate_content(self, **_kwargs):
            return SimpleNamespace(function_calls=[], text=texto)

    return GeminiLLMClient(client=SimpleNamespace(models=FakeModels()), retry_delays=(0, 0))


def test_agente_inventario_ordena_agotados_y_criticidad_y_crea_log(
    client: TestClient, db_session: Session, monkeypatch: pytest.MonkeyPatch
):
    sucursal = Sucursal(nombre="Nova Agente Inv", ciudad="Medellín", activa=True)
    cat = Categoria(nombre="Abarrotes")
    prov = Proveedor(nombre="Prov Agente", email="agente@example.com", activo=True)
    db_session.add_all([sucursal, cat, prov])
    db_session.flush()

    p_0 = Producto(
        sku="AG-0",
        nombre="Producto Cero",
        categoria_id=cat.id,
        proveedor_id=prov.id,
        precio_venta=Decimal("2000.00"),
        costo_unitario=Decimal("1000.00"),
        stock_minimo=10,
        activo=True,
    )
    p_5 = Producto(
        sku="AG-5",
        nombre="Producto Cinco",
        categoria_id=cat.id,
        proveedor_id=prov.id,
        precio_venta=Decimal("2000.00"),
        costo_unitario=Decimal("1000.00"),
        stock_minimo=10,
        activo=True,
    )
    p_8 = Producto(
        sku="AG-8",
        nombre="Producto Ocho",
        categoria_id=cat.id,
        proveedor_id=prov.id,
        precio_venta=Decimal("2000.00"),
        costo_unitario=Decimal("1000.00"),
        stock_minimo=10,
        activo=True,
    )
    db_session.add_all([p_0, p_5, p_8])
    db_session.flush()

    db_session.add_all(
        [
            Inventario(sucursal_id=sucursal.id, producto_id=p_8.id, cantidad=8),
            Inventario(sucursal_id=sucursal.id, producto_id=p_0.id, cantidad=0),
            Inventario(sucursal_id=sucursal.id, producto_id=p_5.id, cantidad=5),
        ]
    )
    db_session.commit()

    monkeypatch.setattr(
        "app.ai.agents.inventario_agent.GeminiLLMClient",
        lambda: _fake_llm("Prioridad por agotados y criticidad."),
    )

    resp = client.post("/agentes/inventario", json={"sucursal_id": sucursal.id})
    assert resp.status_code == 200
    data = resp.json()
    assert data["agente"] == "inventario"
    assert len(data["hallazgos"]) == 3
    assert "cantidad=0" in data["hallazgos"][0]
    assert "cantidad=5" in data["hallazgos"][1]
    assert "cantidad=8" in data["hallazgos"][2]

    assert db_session.scalar(select(func.count(AgenteLog.id))) == 1


def test_agente_inventario_stock_3_minimo_10_sugiere_17(
    client: TestClient, db_session: Session, monkeypatch: pytest.MonkeyPatch
):
    sucursal = Sucursal(nombre="Nova Sug", ciudad="Medellín", activa=True)
    cat = Categoria(nombre="Aseo")
    prov = Proveedor(nombre="Prov Sug", email="sug@example.com", activo=True)
    db_session.add_all([sucursal, cat, prov])
    db_session.flush()

    prod = Producto(
        sku="SUG-001",
        nombre="Jabón",
        categoria_id=cat.id,
        proveedor_id=prov.id,
        precio_venta=Decimal("3000.00"),
        costo_unitario=Decimal("1500.00"),
        stock_minimo=10,
        activo=True,
    )
    db_session.add(prod)
    db_session.flush()
    db_session.add(Inventario(sucursal_id=sucursal.id, producto_id=prod.id, cantidad=3))
    db_session.commit()

    monkeypatch.setattr(
        "app.ai.agents.inventario_agent.GeminiLLMClient",
        lambda: _fake_llm("Reponer 17 unidades."),
    )

    resp = client.post("/agentes/inventario", json={"sucursal_id": sucursal.id})
    assert resp.status_code == 200
    assert "Reponer 17 unidades" in resp.json()["recomendaciones"][0]


def test_agente_comercial_desde_mayor_hasta_responde_422(client: TestClient):
    hoy = date.today()
    resp = client.post(
        "/agentes/comercial",
        json={
            "desde": hoy.isoformat(),
            "hasta": (hoy - timedelta(days=5)).isoformat(),
            "sucursal_id": None,
        },
    )
    assert resp.status_code == 422


def test_agente_comercial_ventas_totales_coincide_con_kpi_resumen(
    client: TestClient, db_session: Session, monkeypatch: pytest.MonkeyPatch
):
    sucursal = Sucursal(nombre="Nova Com", ciudad="Medellín", activa=True)
    cat = Categoria(nombre="Bebidas")
    prov = Proveedor(nombre="Prov Com", email="com@example.com", activo=True)
    db_session.add_all([sucursal, cat, prov])
    db_session.flush()

    prod = Producto(
        sku="COM-001",
        nombre="Agua",
        categoria_id=cat.id,
        proveedor_id=prov.id,
        precio_venta=Decimal("2500.00"),
        costo_unitario=Decimal("1200.00"),
        stock_minimo=5,
        activo=True,
    )
    db_session.add(prod)
    db_session.flush()

    venta = Venta(sucursal_id=sucursal.id, total=Decimal("7500.00"), estado="completada")
    db_session.add(venta)
    db_session.flush()
    db_session.add(
        DetalleVenta(
            venta_id=venta.id,
            producto_id=prod.id,
            cantidad=3,
            precio_unitario=Decimal("2500.00"),
            costo_unitario=Decimal("1200.00"),
        )
    )
    db_session.commit()

    monkeypatch.setattr(
        "app.ai.agents.comercial_agent.GeminiLLMClient",
        lambda: _fake_llm("Análisis comercial completo."),
    )

    hoy = date.today()
    desde = hoy - timedelta(days=7)
    resp = client.post(
        "/agentes/comercial",
        json={
            "desde": desde.isoformat(),
            "hasta": hoy.isoformat(),
            "sucursal_id": sucursal.id,
        },
    )
    assert resp.status_code == 200
    data = resp.json()

    kpi = obtener_resumen_kpi(db_session, desde=desde, hasta=hoy, sucursal_id=sucursal.id)
    ventas_totales = next(k.valor for k in kpi.kpis if k.nombre == "Ventas totales")
    assert str(ventas_totales) in data["hallazgos"][0]
    assert db_session.scalar(select(func.count(AgenteLog.id))) == 1


def test_agente_comercial_sin_palabras_externas_y_recomendaciones_con_cifras(
    client: TestClient, db_session: Session, monkeypatch: pytest.MonkeyPatch
):
    sucursal = Sucursal(nombre="Nova Calidad", ciudad="Medellín", activa=True)
    cat = Categoria(nombre="Lácteos")
    prov = Proveedor(nombre="Prov Cal", email="cal@example.com", activo=True)
    db_session.add_all([sucursal, cat, prov])
    db_session.flush()

    prod = Producto(
        sku="CAL-001",
        nombre="Yogur",
        categoria_id=cat.id,
        proveedor_id=prov.id,
        precio_venta=Decimal("3000.00"),
        costo_unitario=Decimal("1500.00"),
        stock_minimo=5,
        activo=True,
    )
    db_session.add(prod)
    db_session.flush()

    venta = Venta(sucursal_id=sucursal.id, total=Decimal("3000.00"), estado="completada")
    db_session.add(venta)
    db_session.flush()
    db_session.add(
        DetalleVenta(
            venta_id=venta.id,
            producto_id=prod.id,
            cantidad=1,
            precio_unitario=Decimal("3000.00"),
            costo_unitario=Decimal("1500.00"),
        )
    )
    db_session.commit()

    monkeypatch.setattr(
        "app.ai.agents.comercial_agent.GeminiLLMClient",
        lambda: _fake_llm("Resumen comercial basado en datos reales."),
    )

    hoy = date.today()
    resp = client.post(
        "/agentes/comercial",
        json={
            "desde": (hoy - timedelta(days=7)).isoformat(),
            "hasta": hoy.isoformat(),
            "sucursal_id": sucursal.id,
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    resumen_lower = data["resumen"].lower()
    assert "caducidad" not in resumen_lower
    assert "merma" not in resumen_lower
    assert "estancamiento" not in resumen_lower
    for rec in data["recomendaciones"]:
        assert re.search(r"\d", rec) is not None


def test_agente_inventario_mas_de_15_hallazgos_indica_productos_mas(
    client: TestClient, db_session: Session, monkeypatch: pytest.MonkeyPatch
):
    sucursal = Sucursal(nombre="Nova 16", ciudad="Medellín", activa=True)
    cat = Categoria(nombre="General")
    prov = Proveedor(nombre="Prov 16", email="p16@example.com", activo=True)
    db_session.add_all([sucursal, cat, prov])
    db_session.flush()

    for i in range(1, 17):
        prod = Producto(
            sku=f"M16-{i:02d}",
            nombre=f"Producto {i:02d}",
            categoria_id=cat.id,
            proveedor_id=prov.id,
            precio_venta=Decimal("1000.00"),
            costo_unitario=Decimal("500.00"),
            stock_minimo=10,
            activo=True,
        )
        db_session.add(prod)
        db_session.flush()
        db_session.add(Inventario(sucursal_id=sucursal.id, producto_id=prod.id, cantidad=2))

    db_session.commit()

    monkeypatch.setattr(
        "app.ai.agents.inventario_agent.GeminiLLMClient",
        lambda: _fake_llm("Resumen de inventario."),
    )

    resp = client.post("/agentes/inventario", json={"sucursal_id": sucursal.id})
    assert resp.status_code == 200
    assert "productos más" in resp.json()["resumen"].lower()


def test_agente_comercial_dias_cero_recomendacion_correcta(
    client: TestClient, db_session: Session, monkeypatch: pytest.MonkeyPatch
):
    """Un producto con dias_con_ventas=0 genera recomendación 'actualmente 0 días'
    y no contiene otro número distinto de 0."""
    sucursal = Sucursal(nombre="Nova DiasCero", ciudad="Medellín", activa=True)
    cat = Categoria(nombre="Panadería")
    prov = Proveedor(nombre="Prov D0", email="d0@example.com", activo=True)
    db_session.add_all([sucursal, cat, prov])
    db_session.flush()

    prod = Producto(
        sku="D0-001",
        nombre="Pan Integral",
        categoria_id=cat.id,
        proveedor_id=prov.id,
        precio_venta=Decimal("5000.00"),
        costo_unitario=Decimal("2500.00"),
        stock_minimo=5,
        activo=True,
    )
    db_session.add(prod)
    db_session.flush()
    # Inventario normal pero sin ventas → dias_con_ventas = 0
    db_session.add(Inventario(sucursal_id=sucursal.id, producto_id=prod.id, cantidad=20))
    db_session.commit()

    monkeypatch.setattr(
        "app.ai.agents.comercial_agent.GeminiLLMClient",
        lambda: _fake_llm("Resumen sin cifras inventadas."),
    )

    hoy = date.today()
    resp = client.post(
        "/agentes/comercial",
        json={
            "desde": (hoy - timedelta(days=7)).isoformat(),
            "hasta": hoy.isoformat(),
            "sucursal_id": sucursal.id,
        },
    )
    assert resp.status_code == 200
    data = resp.json()

    # Buscar la recomendación que menciona nuestro producto
    recs_producto = [r for r in data["recomendaciones"] if "Pan Integral" in r]
    assert len(recs_producto) >= 1, f"Falta recomendación para Pan Integral: {data['recomendaciones']}"
    rec = recs_producto[0]
    assert "0 días con ventas entre" in rec
    # Debe contener las fechas del periodo analizado
    assert (hoy - timedelta(days=7)).isoformat() in rec
    assert hoy.isoformat() in rec


def test_agente_comercial_llm_no_inyecta_cifras_en_recomendaciones(
    client: TestClient, db_session: Session, monkeypatch: pytest.MonkeyPatch
):
    """Aunque el LLM intente escribir cifras inventadas, las recomendaciones se
    construyen con código y no contienen esas cifras."""
    sucursal = Sucursal(nombre="Nova LLMFake", ciudad="Medellín", activa=True)
    cat = Categoria(nombre="Snacks")
    prov = Proveedor(nombre="Prov LF", email="lf@example.com", activo=True)
    db_session.add_all([sucursal, cat, prov])
    db_session.flush()

    prod = Producto(
        sku="LF-001",
        nombre="Papas Fritas",
        categoria_id=cat.id,
        proveedor_id=prov.id,
        precio_venta=Decimal("4000.00"),
        costo_unitario=Decimal("2000.00"),
        stock_minimo=5,
        activo=True,
    )
    db_session.add(prod)
    db_session.flush()
    db_session.add(Inventario(sucursal_id=sucursal.id, producto_id=prod.id, cantidad=15))
    db_session.commit()

    # LLM falso que intenta inyectar cifras inventadas en su resumen
    monkeypatch.setattr(
        "app.ai.agents.comercial_agent.GeminiLLMClient",
        lambda: _fake_llm(
            "Las ventas cayeron un 85% con 999 unidades perdidas y 42 días de estancamiento."
        ),
    )

    hoy = date.today()
    resp = client.post(
        "/agentes/comercial",
        json={
            "desde": (hoy - timedelta(days=7)).isoformat(),
            "hasta": hoy.isoformat(),
            "sucursal_id": sucursal.id,
        },
    )
    assert resp.status_code == 200
    data = resp.json()

    # Las recomendaciones son construidas por código, no por el LLM.
    # No deben contener las cifras inventadas "85", "999", "42".
    for rec in data["recomendaciones"]:
        assert "999" not in rec, f"Cifra inventada '999' encontrada en recomendación: {rec}"
        assert "85%" not in rec, f"Cifra inventada '85%' encontrada en recomendación: {rec}"
        assert "42 días" not in rec, f"Cifra inventada '42 días' encontrada en recomendación: {rec}"


def test_agente_comercial_umbral_variacion_recomendacion(
    client: TestClient, db_session: Session, monkeypatch: pytest.MonkeyPatch
):
    """Un producto con variación de -0.92% no genera recomendación de revisar estrategia,
    mientras que uno con -34.85% sí genera recomendación (umbral >= 10%)."""
    sucursal = Sucursal(nombre="Nova Umbral", ciudad="Medellín", activa=True)
    cat = Categoria(nombre="Bebidas")
    prov = Proveedor(nombre="Prov Umbral", email="umbral@example.com", activo=True)
    db_session.add_all([sucursal, cat, prov])
    db_session.flush()

    p_leve = Producto(
        sku="UMB-001",
        nombre="Jugo Leve",
        categoria_id=cat.id,
        proveedor_id=prov.id,
        precio_venta=Decimal("2000.00"),
        costo_unitario=Decimal("1000.00"),
        stock_minimo=5,
        activo=True,
    )
    p_fuerte = Producto(
        sku="UMB-002",
        nombre="Gaseosa Fuerte",
        categoria_id=cat.id,
        proveedor_id=prov.id,
        precio_venta=Decimal("3000.00"),
        costo_unitario=Decimal("1500.00"),
        stock_minimo=5,
        activo=True,
    )
    db_session.add_all([p_leve, p_fuerte])
    db_session.flush()

    # Mock de tools.ventas_por_producto y tools.tendencia_ventas para controlar las variaciones exactas
    def fake_ventas_por_prod(*_args, **_kwargs):
        return {
            "sin_datos": False,
            "items": [
                {"producto_id": p_leve.id, "nombre": p_leve.nombre, "unidades": 100, "ingresos": "200000.00"},
                {"producto_id": p_fuerte.id, "nombre": p_fuerte.nombre, "unidades": 100, "ingresos": "300000.00"},
            ],
        }

    def fake_tendencia(_db, producto_id, desde, hasta):
        if producto_id == p_leve.id:
            # Variación -0.92% (< 10% en valor absoluto)
            return {
                "producto_id": p_leve.id,
                "desde": desde,
                "hasta": hasta,
                "dias": 30,
                "dias_con_ventas": 15,
                "unidades_primer_periodo": 108,
                "unidades_segundo_periodo": 107,
                "variacion_porcentaje": -0.92,
                "sin_datos": False,
                "sin_datos_suficientes": False,
            }
        # Variación -34.85% (>= 10% en valor absoluto)
        return {
            "producto_id": p_fuerte.id,
            "desde": desde,
            "hasta": hasta,
            "dias": 30,
            "dias_con_ventas": 20,
            "unidades_primer_periodo": 100,
            "unidades_segundo_periodo": 65,
            "variacion_porcentaje": -34.85,
            "sin_datos": False,
            "sin_datos_suficientes": False,
        }

    monkeypatch.setattr("app.ai.agents.comercial_agent.tools.ventas_por_producto", fake_ventas_por_prod)
    monkeypatch.setattr("app.ai.agents.comercial_agent.tools.tendencia_ventas", fake_tendencia)
    monkeypatch.setattr(
        "app.ai.agents.comercial_agent.GeminiLLMClient",
        lambda: _fake_llm("Resumen de ventas y rotación."),
    )

    hoy = date.today()
    resp = client.post(
        "/agentes/comercial",
        json={
            "desde": (hoy - timedelta(days=30)).isoformat(),
            "hasta": hoy.isoformat(),
            "sucursal_id": sucursal.id,
        },
    )
    assert resp.status_code == 200
    data = resp.json()

    # Ambos deben aparecer en hallazgos
    hallazgos_texto = " ".join(data["hallazgos"])
    assert "Jugo Leve" in hallazgos_texto
    assert "Gaseosa Fuerte" in hallazgos_texto
    assert "-0.92%" in hallazgos_texto
    assert "-34.85%" in hallazgos_texto

    # En recomendaciones: Jugo Leve (-0.92%) NO debe tener recomendación
    recs_leve = [r for r in data["recomendaciones"] if "Jugo Leve" in r]
    assert len(recs_leve) == 0, f"Jugo Leve no debió generar recomendación: {recs_leve}"

    # Gaseosa Fuerte (-34.85%) SÍ debe tener recomendación
    recs_fuerte = [r for r in data["recomendaciones"] if "Gaseosa Fuerte" in r]
    assert len(recs_fuerte) == 1, f"Gaseosa Fuerte debió generar 1 recomendación: {recs_fuerte}"
    assert "Revisar estrategia comercial o promoción para Gaseosa Fuerte" in recs_fuerte[0]
    assert "-34.85%" in recs_fuerte[0]


def test_agente_comercial_una_sola_recomendacion_por_producto(
    client: TestClient, db_session: Session, monkeypatch: pytest.MonkeyPatch
):
    """Cuando un mismo producto aparece en la lista de más vendidos (top) y también
    en la de baja rotación, la lista final contiene solo una recomendación para ese producto."""
    sucursal = Sucursal(nombre="Nova NoDup", ciudad="Medellín", activa=True)
    cat = Categoria(nombre="Abarrotes")
    prov = Proveedor(nombre="Prov NoDup", email="nodup@example.com", activo=True)
    db_session.add_all([sucursal, cat, prov])
    db_session.flush()

    prod = Producto(
        sku="NDP-001",
        nombre="Arroz Especial",
        categoria_id=cat.id,
        proveedor_id=prov.id,
        precio_venta=Decimal("4000.00"),
        costo_unitario=Decimal("2000.00"),
        stock_minimo=10,
        activo=True,
    )
    db_session.add(prod)
    db_session.flush()

    # Mockeamos que el producto aparece TANTO en ventas_por_producto como en productos_baja_rotacion
    def fake_top(*_args, **_kwargs):
        return {
            "sin_datos": False,
            "items": [
                {"producto_id": prod.id, "nombre": prod.nombre, "unidades": 50, "ingresos": "200000.00"}
            ],
        }

    def fake_baja(*_args, **_kwargs):
        return {
            "sin_datos": False,
            "items": [
                {"producto_id": prod.id, "sku": prod.sku, "nombre": prod.nombre, "unidades_vendidas": 5, "umbral": 10}
            ],
        }

    def fake_tendencia(_db, producto_id, desde, hasta):
        return {
            "producto_id": producto_id,
            "desde": desde,
            "hasta": hasta,
            "dias": 30,
            "dias_con_ventas": 15,
            "unidades_primer_periodo": 80,
            "unidades_segundo_periodo": 40,
            "variacion_porcentaje": -50.0,
            "sin_datos": False,
            "sin_datos_suficientes": False,
        }

    monkeypatch.setattr("app.ai.agents.comercial_agent.tools.ventas_por_producto", fake_top)
    monkeypatch.setattr("app.ai.agents.comercial_agent.tools.productos_baja_rotacion", fake_baja)
    monkeypatch.setattr("app.ai.agents.comercial_agent.tools.tendencia_ventas", fake_tendencia)
    monkeypatch.setattr(
        "app.ai.agents.comercial_agent.GeminiLLMClient",
        lambda: _fake_llm("Resumen comercial sin duplicados."),
    )

    hoy = date.today()
    resp = client.post(
        "/agentes/comercial",
        json={
            "desde": (hoy - timedelta(days=30)).isoformat(),
            "hasta": hoy.isoformat(),
            "sucursal_id": sucursal.id,
        },
    )
    assert resp.status_code == 200
    data = resp.json()

    # Hallazgos puede contenerlo dos veces (como top y como baja rotación)
    hallazgos_prod = [h for h in data["hallazgos"] if "Arroz Especial" in h]
    assert len(hallazgos_prod) == 2

    # Pero recomendaciones DEBE contener exactamente una sola recomendación para ese producto
    recs_prod = [r for r in data["recomendaciones"] if "Arroz Especial" in r]
    assert len(recs_prod) == 1, f"Se esperaba exactamente 1 recomendación para el producto, se encontraron {len(recs_prod)}: {recs_prod}"
