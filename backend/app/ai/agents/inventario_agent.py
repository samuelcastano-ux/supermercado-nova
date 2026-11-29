import json
from typing import Any

from sqlalchemy.orm import Session

from app.ai import tools
from app.ai.agents.base_agent import AgenteResponse, registrar_log_agente
from app.services.llm_client import GeminiLLMClient

SYSTEM_PROMPT_INVENTARIO = (
    "Eres el analista de inventario de SuperMercado Nova. "
    "Recibes hallazgos y recomendaciones ya calculados y ordenados por el sistema. "
    "Redacta un resumen claro en español explicando los criterios de priorización "
    "(agotados primero, luego mayor criticidad y orden alfabético). "
    "No modifiques el orden ni inventes cifras."
)


def ejecutar_agente_inventario(
    db: Session,
    sucursal_id: int | None = None,
    llm_client: GeminiLLMClient | None = None,
) -> AgenteResponse:
    client = llm_client or GeminiLLMClient()
    tools_usadas: list[str] = []

    res_agotados = tools.productos_agotados(db, sucursal_id=sucursal_id)
    tools_usadas.append("productos_agotados")
    res_bajo_min = tools.productos_bajo_minimo(db, sucursal_id=sucursal_id)
    tools_usadas.append("productos_bajo_minimo")

    # Consolidar pares (sucursal_id, producto_id)
    pares: dict[tuple[int, int], dict[str, Any]] = {}
    for item in res_bajo_min.get("items", []):
        clave = (item["sucursal_id"], item["producto_id"])
        pares[clave] = {
            "sucursal_id": item["sucursal_id"],
            "sucursal": item["sucursal"],
            "producto_id": item["producto_id"],
            "sku": item["sku"],
            "producto": item["producto"],
            "cantidad": item["cantidad"],
            "stock_minimo": item["stock_minimo"],
        }
    for item in res_agotados.get("items", []):
        clave = (item["sucursal_id"], item["producto_id"])
        if clave not in pares:
            pares[clave] = {
                "sucursal_id": item["sucursal_id"],
                "sucursal": item["sucursal"],
                "producto_id": item["producto_id"],
                "sku": item["sku"],
                "producto": item["producto"],
                "cantidad": 0,
                "stock_minimo": 0,
            }

    lista_items = list(pares.values())
    for it in lista_items:
        stock_min = it["stock_minimo"]
        cantidad = it["cantidad"]
        it["criticidad"] = (
            round((stock_min - cantidad) / stock_min, 4) if stock_min > 0 else 0.0
        )
        it["cantidad_sugerida"] = max(0, stock_min * 2 - cantidad)

    lista_items.sort(
        key=lambda x: (0 if x["cantidad"] == 0 else 1, -x["criticidad"], x["producto"].lower())
    )

    hallazgos: list[str] = []
    recomendaciones: list[str] = []

    if not lista_items:
        hallazgos.append("No hay datos para productos agotados o bajo stock mínimo.")
    else:
        for it in lista_items:
            estado = "AGOTADO" if it["cantidad"] == 0 else "BAJO MÍNIMO"
            hallazgos.append(
                f"[{estado}] {it['producto']} (SKU {it['sku']}) en {it['sucursal']}: "
                f"cantidad={it['cantidad']}, mínimo={it['stock_minimo']}, "
                f"criticidad={it['criticidad']:.2f}."
            )
            recomendaciones.append(
                f"Reponer {it['cantidad_sugerida']} unidades de {it['producto']} "
                f"en {it['sucursal']}."
            )

    prompt = (
        "Redacta un resumen ejecutivo en español sobre el estado del inventario y los "
        "criterios de priorización a partir de estos hallazgos y recomendaciones:\n"
        f"{json.dumps({'hallazgos': hallazgos[:15], 'recomendaciones': recomendaciones[:15]}, ensure_ascii=False)}"
    )
    resumen = client.generar_con_tools(
        system_instruction=SYSTEM_PROMPT_INVENTARIO,
        prompt=prompt,
        declarations=[],
        tool_handlers={},
        max_calls=1,
    )
    if len(hallazgos) > 15:
        sufijo = f"y {len(hallazgos) - 15} productos más; ver la lista de hallazgos"
        if sufijo not in resumen:
            resumen = f"{resumen.rstrip()} ({sufijo})."

    consulta_log = f"sucursal_id={sucursal_id}"
    registrar_log_agente(db, agente="inventario", consulta=consulta_log, resumen=resumen)

    return AgenteResponse(
        agente="inventario",
        resumen=resumen,
        hallazgos=hallazgos,
        recomendaciones=recomendaciones,
        tools_usadas=tools_usadas,
    )
