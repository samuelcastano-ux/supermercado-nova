import json
from datetime import date
from typing import Any

from sqlalchemy.orm import Session

from app.ai import tools
from app.ai.agents.base_agent import AgenteResponse, registrar_log_agente
from app.services.llm_client import GeminiLLMClient

UMBRAL_VARIACION_RECOMENDACION = 10.0

SYSTEM_PROMPT_COMERCIAL = (
    "Eres el analista comercial de SuperMercado Nova. "
    "Solo debes resumir los hallazgos identificados en los datos. "
    "Está estrictamente prohibido escribir secciones de 'acciones', 'estrategias', "
    "'recomendaciones' o 'sugerencias' en el campo resumen. "
    "Solo puedes afirmar cifras que estén explícitamente en los hallazgos. "
    "Está prohibido mencionar causas externas que no estén en los datos: caducidad, "
    "mermas, estancamiento, competencia, precios, temporadas o cualquier explicación externa. "
    "Si un producto tiene pocos días con ventas, indica que no hay datos suficientes para "
    "medir tendencia sin interpretarlo como un problema. "
    "Redacta un resumen claro en español basado únicamente en los hallazgos."
)


def ejecutar_agente_comercial(
    db: Session,
    desde: date,
    hasta: date,
    sucursal_id: int | None = None,
    llm_client: GeminiLLMClient | None = None,
) -> AgenteResponse:
    client = llm_client or GeminiLLMClient()
    desde_str = desde.isoformat()
    hasta_str = hasta.isoformat()
    tools_usadas: list[str] = []

    res_kpi = tools.kpi_resumen(db, desde=desde_str, hasta=hasta_str, sucursal_id=sucursal_id)
    tools_usadas.append("kpi_resumen")

    res_top = tools.ventas_por_producto(
        db, desde=desde_str, hasta=hasta_str, sucursal_id=sucursal_id, limite=10
    )
    tools_usadas.append("ventas_por_producto")

    tendencias_top: list[dict[str, Any]] = []
    for prod in res_top.get("items", [])[:5]:
        t = tools.tendencia_ventas(db, producto_id=prod["producto_id"], desde=desde_str, hasta=hasta_str)
        if "tendencia_ventas" not in tools_usadas:
            tools_usadas.append("tendencia_ventas")
        tendencias_top.append({"producto_id": prod["producto_id"], "producto": prod["nombre"], "tendencia": t})

    res_baja = tools.productos_baja_rotacion(db, dias=30)
    tools_usadas.append("productos_baja_rotacion")

    tendencias_baja: list[dict[str, Any]] = []
    for prod in res_baja.get("items", [])[:3]:
        t = tools.tendencia_ventas(db, producto_id=prod["producto_id"], desde=desde_str, hasta=hasta_str)
        if "tendencia_ventas" not in tools_usadas:
            tools_usadas.append("tendencia_ventas")
        tendencias_baja.append({"producto_id": prod["producto_id"], "producto": prod["nombre"], "tendencia": t})

    hallazgos: list[str] = []
    kpis_map = {k["nombre"]: k for k in res_kpi.get("kpis", [])}
    ventas_totales = kpis_map.get("Ventas totales", {}).get("valor", "0.00")
    ticket_promedio = kpis_map.get("Ticket promedio", {}).get("valor", "0.00")
    hallazgos.append(f"Ventas totales del periodo ({desde_str} a {hasta_str}): {ventas_totales}.")
    hallazgos.append(f"Ticket promedio del periodo: {ticket_promedio}.")

    por_sucursal = res_kpi.get("ventas_por_sucursal", [])
    if not por_sucursal:
        hallazgos.append("No hay datos para ventas por sucursal en el periodo.")
    else:
        for s in por_sucursal:
            hallazgos.append(
                f"Sucursal {s['sucursal_nombre']}: {s['total_ventas']} "
                f"({s['cantidad_ventas']} ventas)."
            )

    recomendaciones: list[str] = []
    productos_recomendados: set[int] = set()

    def _procesar_tendencia(etiqueta: str, pid: int, nombre_prod: str, tend: dict[str, Any]) -> None:
        dias_con_ventas = tend.get("dias_con_ventas", 0)
        t_desde = tend.get("desde", desde_str)
        t_hasta = tend.get("hasta", hasta_str)

        if tend.get("sin_datos_suficientes"):
            hallazgos.append(
                f"{etiqueta} {nombre_prod}: No hay datos suficientes para medir tendencia "
                "(menos de 7 días con ventas)."
            )
            if pid not in productos_recomendados:
                productos_recomendados.add(pid)
                recomendaciones.append(
                    f"Monitorear ventas de {nombre_prod} hasta completar al menos 7 días con datos "
                    f"({dias_con_ventas} días con ventas entre {t_desde} y {t_hasta})."
                )
            return

        u1 = tend.get("unidades_primer_periodo", 0)
        u2 = tend.get("unidades_segundo_periodo", 0)
        var = tend.get("variacion_porcentaje", 0)
        nota_base = ", base pequeña, interpretar con cautela" if u1 < 10 else ""
        hallazgos.append(
            f"{etiqueta} {nombre_prod}: variación {var}% "
            f"(primer periodo: {u1} unidades, segundo periodo: {u2} unidades{nota_base})."
        )
        if var < 0 and abs(var) >= UMBRAL_VARIACION_RECOMENDACION:
            if pid not in productos_recomendados:
                productos_recomendados.add(pid)
                recomendaciones.append(
                    f"Revisar estrategia comercial o promoción para {nombre_prod} "
                    f"(variación de {var}%, de {u1} a {u2} unidades)."
                )

    if res_top.get("sin_datos"):
        hallazgos.append("No hay datos para ventas por producto en el periodo.")
    else:
        for t in tendencias_top:
            _procesar_tendencia("Top producto", t["producto_id"], t["producto"], t["tendencia"])

    if res_baja.get("sin_datos"):
        hallazgos.append("No hay datos para productos de baja rotación.")
    else:
        for t in tendencias_baja:
            _procesar_tendencia("Baja rotación", t["producto_id"], t["producto"], t["tendencia"])

    prompt = (
        "Redacta un resumen comercial en español basado exclusivamente en estos hallazgos. "
        "Limítate a resumir los hechos y tendencias de los datos sin proponer acciones ni redactar "
        "recomendaciones (las recomendaciones se generan aparte):\n"
        f"{json.dumps({'hallazgos': hallazgos}, ensure_ascii=False)}"
    )
    resumen = client.generar_con_tools(
        system_instruction=SYSTEM_PROMPT_COMERCIAL,
        prompt=prompt,
        declarations=[],
        tool_handlers={},
        max_calls=1,
    )

    consulta_log = f"desde={desde_str}, hasta={hasta_str}, sucursal_id={sucursal_id}"
    registrar_log_agente(db, agente="comercial", consulta=consulta_log, resumen=resumen)

    return AgenteResponse(
        agente="comercial",
        resumen=resumen,
        hallazgos=hallazgos,
        recomendaciones=recomendaciones,
        tools_usadas=tools_usadas,
    )
