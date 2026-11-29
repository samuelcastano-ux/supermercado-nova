from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from app.config import settings
from app.services.llm_client import GeminiLLMClient


def test_chat_sin_gemini_api_key_responde_503(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "")
    resp = client.post("/chat", json={"pregunta": "¿Qué productos están agotados?"})
    assert resp.status_code == 503
    assert resp.json()["error"]["codigo"] == "servicio_ia_no_disponible"


def test_chat_con_cliente_falso_llama_tool_y_devuelve_tools_usadas(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
):
    class FakeModels:
        def __init__(self) -> None:
            self.calls = 0

        def generate_content(self, **_kwargs):
            self.calls += 1
            if self.calls == 1:
                fc = SimpleNamespace(name="productos_agotados", args={})
                return SimpleNamespace(
                    function_calls=[fc],
                    candidates=[SimpleNamespace(content="model_turn")],
                    text="",
                )
            return SimpleNamespace(
                function_calls=[],
                text="No hay datos de productos agotados en el inventario.",
            )

    fake_llm = GeminiLLMClient(client=SimpleNamespace(models=FakeModels()))
    monkeypatch.setattr("app.ai.chatbot.GeminiLLMClient", lambda: fake_llm)

    resp = client.post("/chat", json={"pregunta": "¿Hay productos agotados?"})
    assert resp.status_code == 200
    data = resp.json()
    assert "productos_agotados" in data["tools_usadas"]
    assert data["resumen_resultados"][0]["sin_datos"] is True
    assert "no hay datos" in data["respuesta"].lower()


def test_chat_producto_sin_datos_indica_sin_datos(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
):
    class FakeModelsSinDatos:
        def __init__(self) -> None:
            self.calls = 0

        def generate_content(self, **_kwargs):
            self.calls += 1
            if self.calls == 1:
                fc = SimpleNamespace(name="consultar_stock", args={"producto_id": 9999})
                return SimpleNamespace(
                    function_calls=[fc],
                    candidates=[SimpleNamespace(content="model_turn")],
                    text="",
                )
            return SimpleNamespace(
                function_calls=[],
                text="La consulta devolvió sin_datos: no hay registros para ese producto.",
            )

    fake_llm = GeminiLLMClient(client=SimpleNamespace(models=FakeModelsSinDatos()))
    monkeypatch.setattr("app.ai.chatbot.GeminiLLMClient", lambda: fake_llm)

    resp = client.post("/chat", json={"pregunta": "¿Cuánto stock tiene el producto 9999?"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["tools_usadas"] == ["consultar_stock"]
    assert data["resumen_resultados"][0]["sin_datos"] is True
    assert "sin_datos" in data["respuesta"].lower() or "no hay" in data["respuesta"].lower()
