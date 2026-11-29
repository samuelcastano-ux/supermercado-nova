import re
from typing import Any

from sqlalchemy.orm import Session

from app.ai import tools
from app.ai.tool_schemas import TOOL_DECLARATIONS
from app.services.llm_client import GeminiLLMClient

SYSTEM_PROMPT = (
    "Eres el asistente de datos de SuperMercado Nova. "
    "Respondes únicamente con datos obtenidos de las herramientas disponibles; "
    "nunca inventes cifras ni estimes valores. "
    "Si una herramienta devuelve 'sin_datos': true o una lista vacía, dilo explícitamente. "
    "No tomas decisiones de compra ni modificas datos. "
    "Si la pregunta está fuera del ámbito del negocio de SuperMercado Nova, indícalo claramente."
)


def responder_pregunta(
    db: Session,
    pregunta: str,
    llm_client: GeminiLLMClient | None = None,
) -> dict[str, Any]:
    client = llm_client or GeminiLLMClient()
    tools_usadas: list[str] = []
    resumen_resultados: list[dict[str, Any]] = []

    def _wrap(nombre: str, fn):
        def _handler(args: dict[str, Any]) -> dict[str, Any]:
            resultado = fn(db, **args)
            tools_usadas.append(nombre)
            resumen_resultados.append(
                {
                    "tool": nombre,
                    "sin_datos": resultado.get("sin_datos", False),
                    "total_items": len(resultado.get("items", []))
                    if "items" in resultado
                    else None,
                }
            )
            return resultado

        return _handler

    tool_handlers = {
        "consultar_stock": _wrap("consultar_stock", tools.consultar_stock),
        "productos_bajo_minimo": _wrap("productos_bajo_minimo", tools.productos_bajo_minimo),
        "productos_agotados": _wrap("productos_agotados", tools.productos_agotados),
        "productos_baja_rotacion": _wrap(
            "productos_baja_rotacion", tools.productos_baja_rotacion
        ),
        "ventas_por_producto": _wrap("ventas_por_producto", tools.ventas_por_producto),
        "ventas_por_sucursal": _wrap("ventas_por_sucursal", tools.ventas_por_sucursal),
        "tendencia_ventas": _wrap("tendencia_ventas", tools.tendencia_ventas),
        "pedidos_pendientes": _wrap("pedidos_pendientes", tools.pedidos_pendientes),
        "kpi_resumen": _wrap("kpi_resumen", tools.kpi_resumen),
    }

    respuesta = client.generar_con_tools(
        system_instruction=SYSTEM_PROMPT,
        prompt=pregunta,
        declarations=TOOL_DECLARATIONS,
        tool_handlers=tool_handlers,
        max_calls=5,
    )

    # Si el modelo dio una cifra sin haber llamado ninguna tool, reintenta una vez.
    if not tools_usadas and re.search(r"\d", respuesta):
        respuesta = client.generar_con_tools(
            system_instruction=SYSTEM_PROMPT,
            prompt=(
                f"{pregunta}\n\n"
                "Importante: debes consultar primero las herramientas antes de dar cualquier cifra."
            ),
            declarations=TOOL_DECLARATIONS,
            tool_handlers=tool_handlers,
            max_calls=4,
        )

    return {
        "respuesta": respuesta,
        "tools_usadas": tools_usadas,
        "resumen_resultados": resumen_resultados,
    }
