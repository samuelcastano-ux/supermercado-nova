from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.kpi import KpiResumenResponse
from app.services.kpi_service import obtener_resumen_kpi

router = APIRouter(prefix="/kpi", tags=["KPI"])


@router.get("/resumen", response_model=KpiResumenResponse)
def resumen_kpi(
    desde: date | None = Query(default=None),
    hasta: date | None = Query(default=None),
    sucursal_id: int | None = Query(default=None, gt=0),
    db: Session = Depends(get_db),
):
    return obtener_resumen_kpi(db, desde=desde, hasta=hasta, sucursal_id=sucursal_id)
