from types import SimpleNamespace

import pytest
from google.genai import types

from app.config import settings
from app.services.llm_client import GeminiLLMClient, ServicioIANoDisponibleError


def test_sin_gemini_api_key_responde_503(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "")
    with pytest.raises(ServicioIANoDisponibleError) as exc_info:
        GeminiLLMClient()

    assert exc_info.value.status_code == 503
    assert exc_info.value.codigo == "servicio_ia_no_disponible"


def test_error_cuota_429_responde_503_cuota_ia_agotada():
    class FakeModelsQuota:
        def generate_content(self, **_kwargs):
            raise RuntimeError("429 RESOURCE_EXHAUSTED")

    fake_client = SimpleNamespace(models=FakeModelsQuota())
    llm = GeminiLLMClient(client=fake_client)

    with pytest.raises(ServicioIANoDisponibleError) as exc_info:
        llm.generar_con_tools(
            system_instruction="Eres un asistente.",
            prompt="Hola",
            declarations=[],
            tool_handlers={},
        )

    assert exc_info.value.status_code == 503
    assert exc_info.value.codigo == "cuota_ia_agotada"
    assert (
        exc_info.value.mensaje
        == "Se alcanzó el límite gratuito de la API. Intenta de nuevo más tarde."
    )


def test_function_calling_con_cliente_falso():
    class FakeModelsTools:
        def __init__(self) -> None:
            self.calls = 0

        def generate_content(self, **_kwargs):
            self.calls += 1
            if self.calls == 1:
                fc = SimpleNamespace(name="sumar", args={"a": 2, "b": 3})
                return SimpleNamespace(
                    function_calls=[fc],
                    candidates=[SimpleNamespace(content="model_turn")],
                    text="",
                )
            return SimpleNamespace(function_calls=[], text="El resultado es 5.")

    fake_client = SimpleNamespace(models=FakeModelsTools())
    llm = GeminiLLMClient(client=fake_client)

    decl = types.FunctionDeclaration(
        name="sumar",
        description="Suma dos enteros",
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "a": types.Schema(type=types.Type.INTEGER),
                "b": types.Schema(type=types.Type.INTEGER),
            },
        ),
    )

    respuesta = llm.generar_con_tools(
        system_instruction="Usa herramientas.",
        prompt="Suma 2 y 3",
        declarations=[decl],
        tool_handlers={"sumar": lambda args: args["a"] + args["b"]},
        max_calls=5,
    )
    assert respuesta == "El resultado es 5."
