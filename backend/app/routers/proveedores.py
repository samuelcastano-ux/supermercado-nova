from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.errors import RecursoNoEncontradoError
from app.models import Proveedor
from app.schemas.proveedor import ProveedorCreate, ProveedorResponse, ProveedorUpdate

router = APIRouter(prefix="/proveedores", tags=["Proveedores"])


@router.get("", response_model=list[ProveedorResponse])
def listar_proveedores(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    return db.scalars(select(Proveedor).offset(skip).limit(limit)).all()


@router.get("/{proveedor_id}", response_model=ProveedorResponse)
def obtener_proveedor(proveedor_id: int, db: Session = Depends(get_db)):
    proveedor = db.get(Proveedor, proveedor_id)
    if proveedor is None:
        raise RecursoNoEncontradoError(f"Proveedor {proveedor_id} no encontrado.")
    return proveedor


@router.post("", response_model=ProveedorResponse, status_code=status.HTTP_201_CREATED)
def crear_proveedor(data: ProveedorCreate, db: Session = Depends(get_db)):
    proveedor = Proveedor(**data.model_dump())
    db.add(proveedor)
    db.commit()
    db.refresh(proveedor)
    return proveedor


@router.put("/{proveedor_id}", response_model=ProveedorResponse)
def actualizar_proveedor(
    proveedor_id: int, data: ProveedorUpdate, db: Session = Depends(get_db)
):
    proveedor = db.get(Proveedor, proveedor_id)
    if proveedor is None:
        raise RecursoNoEncontradoError(f"Proveedor {proveedor_id} no encontrado.")
    for campo, valor in data.model_dump(exclude_unset=True).items():
        setattr(proveedor, campo, valor)
    db.commit()
    db.refresh(proveedor)
    return proveedor


@router.delete("/{proveedor_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_proveedor(proveedor_id: int, db: Session = Depends(get_db)):
    proveedor = db.get(Proveedor, proveedor_id)
    if proveedor is None:
        raise RecursoNoEncontradoError(f"Proveedor {proveedor_id} no encontrado.")
    proveedor.activo = False
    db.commit()
