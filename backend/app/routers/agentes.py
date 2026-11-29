from datetime import date, datetime

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, ConfigDict, Field, model_validator
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.agents.base_agent import AgenteResponse
from app.ai.agents.comercial_agent import ejecutar_agente_comercial
from app.ai.agents.inventario_agent import ejecutar_agente_inventario
from app.database import get_db
from app.models import AgenteLog

router = APIRouter(prefix="/agentes", tags=["Agentes IA"])


class AgenteInventarioRequest(BaseModel):
    sucursal_id: int | None = Field(default=None, gt=0)


class AgenteComercialRequest(BaseModel):
    desde: date
    hasta: date
    sucursal_id: int | None = Field(default=None, gt=0)

    @model_validator(mode="after")
    def validar_rango(self) -> "AgenteComercialRequest":
        if self.desde > self.hasta:
            raise ValueError("La fecha 'desde' debe ser menor o igual que 'hasta'.")
        if (self.hasta - self.desde).days > 365:
            raise ValueError("El rango máximo permitido es de 365 días.")
        return self


class AgenteLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    agente: str
    consulta: str
    resumen_respuesta: str
    fecha: datetime


@router.post("/inventario", response_model=AgenteResponse)
def agente_inventario_endpoint(
    data: AgenteInventarioRequest, db: Session = Depends(get_db)
):
    return ejecutar_agente_inventario(db, sucursal_id=data.sucursal_id)


@router.post("/comercial", response_model=AgenteResponse)
def agente_comercial_endpoint(
    data: AgenteComercialRequest, db: Session = Depends(get_db)
):
    return ejecutar_agente_comercial(
        db, desde=data.desde, hasta=data.hasta, sucursal_id=data.sucursal_id
    )


@router.get("/logs", response_model=list[AgenteLogResponse])
def listar_logs_agentes(
    limite: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return db.scalars(
        select(AgenteLog).order_by(AgenteLog.fecha.desc(), AgenteLog.id.desc()).limit(limite)
    ).all()
