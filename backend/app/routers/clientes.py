from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.errors import RecursoNoEncontradoError, ReglaNegocioError
from app.models import Cliente, Venta
from app.schemas.cliente import ClienteCreate, ClienteResponse, ClienteUpdate

router = APIRouter(prefix="/clientes", tags=["Clientes"])


@router.get("", response_model=list[ClienteResponse])
def listar_clientes(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    return db.scalars(select(Cliente).offset(skip).limit(limit)).all()


@router.get("/{cliente_id}", response_model=ClienteResponse)
def obtener_cliente(cliente_id: int, db: Session = Depends(get_db)):
    cliente = db.get(Cliente, cliente_id)
    if cliente is None:
        raise RecursoNoEncontradoError(f"Cliente {cliente_id} no encontrado.")
    return cliente


@router.post("", response_model=ClienteResponse, status_code=status.HTTP_201_CREATED)
def crear_cliente(data: ClienteCreate, db: Session = Depends(get_db)):
    if db.scalar(select(Cliente).where(Cliente.email == data.email)) is not None:
        raise ReglaNegocioError(
            f"Ya existe un cliente con el correo '{data.email}'.",
            codigo="EMAIL_DUPLICADO",
        )
    cliente = Cliente(**data.model_dump())
    db.add(cliente)
    db.commit()
    db.refresh(cliente)
    return cliente


@router.put("/{cliente_id}", response_model=ClienteResponse)
def actualizar_cliente(
    cliente_id: int, data: ClienteUpdate, db: Session = Depends(get_db)
):
    cliente = db.get(Cliente, cliente_id)
    if cliente is None:
        raise RecursoNoEncontradoError(f"Cliente {cliente_id} no encontrado.")
    cambios = data.model_dump(exclude_unset=True)
    if "email" in cambios and cambios["email"] != cliente.email:
        if db.scalar(select(Cliente).where(Cliente.email == cambios["email"])) is not None:
            raise ReglaNegocioError(
                f"Ya existe un cliente con el correo '{cambios['email']}'.",
                codigo="EMAIL_DUPLICADO",
            )
    for campo, valor in cambios.items():
        setattr(cliente, campo, valor)
    db.commit()
    db.refresh(cliente)
    return cliente


@router.delete("/{cliente_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_cliente(cliente_id: int, db: Session = Depends(get_db)):
    cliente = db.get(Cliente, cliente_id)
    if cliente is None:
        raise RecursoNoEncontradoError(f"Cliente {cliente_id} no encontrado.")
    ventas_asociadas = (
        db.scalar(select(func.count(Venta.id)).where(Venta.cliente_id == cliente_id)) or 0
    )
    if ventas_asociadas > 0:
        raise ReglaNegocioError(
            "No se puede eliminar el cliente porque tiene ventas asociadas.",
            codigo="CLIENTE_CON_VENTAS",
        )
    db.delete(cliente)
    db.commit()
