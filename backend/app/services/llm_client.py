import time
from collections.abc import Callable
from typing import Any

from google import genai
from google.genai import types

from app.config import settings
from app.errors import AppError


class ServicioIANoDisponibleError(AppError):
    def __init__(
        self,
        mensaje: str = "El servicio de IA no está disponible.",
        codigo: str = "servicio_ia_no_disponible",
    ) -> None:
        super().__init__(
            codigo=codigo,
            mensaje=mensaje,
            status_code=503,
            detalle=None,
        )


def _es_error_cuota(exc: Exception) -> bool:
    texto = str(exc)
    status_code = getattr(exc, "code", None) or getattr(exc, "status_code", None)
    return status_code == 429 or "429" in texto or "RESOURCE_EXHAUSTED" in texto


def _es_error_saturado(exc: Exception) -> bool:
    texto = str(exc)
    status_code = getattr(exc, "code", None) or getattr(exc, "status_code", None)
    return status_code == 503 or "503" in texto or "UNAVAILABLE" in texto


class GeminiLLMClient:
    """Cliente único para Google Gemini usando google-genai y function calling."""

    def __init__(
        self,
        client: Any | None = None,
        retry_delays: tuple[float, ...] = (3.0, 6.0),
    ) -> None:
        self._retry_delays = retry_delays
        if client is not None:
            self._client = client
            return

        if not settings.GEMINI_API_KEY.strip():
            raise ServicioIANoDisponibleError(
                mensaje="El servicio de IA no está disponible: falta configurar la clave de Gemini.",
                codigo="servicio_ia_no_disponible",
            )
        self._client = genai.Client(api_key=settings.GEMINI_API_KEY)

    def generar_con_tools(
        self,
        system_instruction: str,
        prompt: str,
        declarations: list[types.FunctionDeclaration],
        tool_handlers: dict[str, Callable[[dict[str, Any]], Any]],
        max_calls: int = 5,
    ) -> str:
        tools = [types.Tool(function_declarations=declarations)] if declarations else None
        config = types.GenerateContentConfig(
            system_instruction=system_instruction,
            tools=tools,
        )

        contents: list[Any] = [prompt]
        llamadas = 0

        while llamadas < max_calls:
            llamadas += 1
            response = None
            max_intentos = 1 + len(self._retry_delays)
            for intento in range(max_intentos):
                try:
                    response = self._client.models.generate_content(
                        model=settings.GEMINI_MODEL,
                        contents=contents,
                        config=config,
                    )
                    break
                except Exception as exc:
                    if _es_error_cuota(exc):
                        raise ServicioIANoDisponibleError(
                            mensaje="Se alcanzó el límite gratuito de la API. Intenta de nuevo más tarde.",
                            codigo="cuota_ia_agotada",
                        ) from None
                    if _es_error_saturado(exc):
                        if intento < len(self._retry_delays):
                            delay = self._retry_delays[intento]
                            if delay > 0:
                                time.sleep(delay)
                            continue
                        raise ServicioIANoDisponibleError(
                            mensaje="El servicio de IA está saturado. Intenta de nuevo en unos minutos.",
                            codigo="servicio_ia_saturado",
                        ) from None
                    raise ServicioIANoDisponibleError(
                        mensaje="No fue posible obtener respuesta del servicio de IA.",
                        codigo="servicio_ia_no_disponible",
                    ) from None

            function_calls = getattr(response, "function_calls", None) or []
            if not function_calls:
                return (getattr(response, "text", None) or "").strip()

            if getattr(response, "candidates", None):
                contents.append(response.candidates[0].content)

            partes_respuesta: list[types.Part] = []
            for fc in function_calls:
                nombre = fc.name
                args = dict(fc.args or {})
                handler = tool_handlers.get(nombre)
                if handler is None:
                    resultado: Any = {"error": f"Herramienta '{nombre}' no registrada."}
                else:
                    resultado = handler(args)
                partes_respuesta.append(
                    types.Part.from_function_response(
                        name=nombre,
                        response={"result": resultado},
                    )
                )

            contents.append(types.Content(role="user", parts=partes_respuesta))

        raise ServicioIANoDisponibleError(
            mensaje="Se alcanzó el máximo de llamadas permitidas para esta consulta.",
            codigo="limite_llamadas_ia",
        )
