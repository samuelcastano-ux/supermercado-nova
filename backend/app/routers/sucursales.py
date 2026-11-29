from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.errors import RecursoNoEncontradoError
from app.models import Sucursal
from app.schemas.sucursal import SucursalCreate, SucursalResponse, SucursalUpdate

router = APIRouter(prefix="/sucursales", tags=["Sucursales"])


@router.get("", response_model=list[SucursalResponse])
def listar_sucursales(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    return db.scalars(select(Sucursal).offset(skip).limit(limit)).all()


@router.get("/{sucursal_id}", response_model=SucursalResponse)
def obtener_sucursal(sucursal_id: int, db: Session = Depends(get_db)):
    sucursal = db.get(Sucursal, sucursal_id)
    if sucursal is None:
        raise RecursoNoEncontradoError(f"Sucursal {sucursal_id} no encontrada.")
    return sucursal


@router.post("", response_model=SucursalResponse, status_code=status.HTTP_201_CREATED)
def crear_sucursal(data: SucursalCreate, db: Session = Depends(get_db)):
    sucursal = Sucursal(**data.model_dump())
    db.add(sucursal)
    db.commit()
    db.refresh(sucursal)
    return sucursal


@router.put("/{sucursal_id}", response_model=SucursalResponse)
def actualizar_sucursal(
    sucursal_id: int, data: SucursalUpdate, db: Session = Depends(get_db)
):
    sucursal = db.get(Sucursal, sucursal_id)
    if sucursal is None:
        raise RecursoNoEncontradoError(f"Sucursal {sucursal_id} no encontrada.")
    for campo, valor in data.model_dump(exclude_unset=True).items():
        setattr(sucursal, campo, valor)
    db.commit()
    db.refresh(sucursal)
    return sucursal


@router.delete("/{sucursal_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_sucursal(sucursal_id: int, db: Session = Depends(get_db)):
    sucursal = db.get(Sucursal, sucursal_id)
    if sucursal is None:
        raise RecursoNoEncontradoError(f"Sucursal {sucursal_id} no encontrada.")
    sucursal.activa = False
    db.commit()
