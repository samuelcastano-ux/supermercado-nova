from typing import Literal

from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.models import AgenteLog

AVISO_IA = "Generado por IA: requiere validación humana"


class AgenteResponse(BaseModel):
    agente: Literal["inventario", "comercial"]
    resumen: str
    hallazgos: list[str]
    recomendaciones: list[str]
    tools_usadas: list[str]
    generado_por_ia: bool = True
    aviso: str = AVISO_IA


def registrar_log_agente(
    db: Session,
    agente: str,
    consulta: str,
    resumen: str,
) -> None:
    log = AgenteLog(
        agente=agente,
        consulta=consulta,
        resumen_respuesta=resumen[:500],
    )
    db.add(log)
    db.commit()
