from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.errors import RecursoNoEncontradoError
from app.models import Venta
from app.schemas.venta import VentaCreate, VentaResponse
from app.services.venta_service import anular_venta, registrar_venta

router = APIRouter(prefix="/ventas", tags=["Ventas"])


@router.get("", response_model=list[VentaResponse])
def listar_ventas(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    return db.scalars(
        select(Venta)
        .options(selectinload(Venta.detalles))
        .order_by(Venta.id.desc())
        .offset(skip)
        .limit(limit)
    ).all()


@router.get("/{venta_id}", response_model=VentaResponse)
def obtener_venta(venta_id: int, db: Session = Depends(get_db)):
    venta = db.scalar(
        select(Venta).options(selectinload(Venta.detalles)).where(Venta.id == venta_id)
    )
    if venta is None:
        raise RecursoNoEncontradoError(f"Venta {venta_id} no encontrada.")
    return venta


@router.post("", response_model=VentaResponse, status_code=status.HTTP_201_CREATED)
def crear_venta(data: VentaCreate, db: Session = Depends(get_db)):
    return registrar_venta(db, data)


@router.post("/{venta_id}/anular", response_model=VentaResponse)
def anular_venta_endpoint(venta_id: int, db: Session = Depends(get_db)):
    return anular_venta(db, venta_id)
