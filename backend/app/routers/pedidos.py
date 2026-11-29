from fastapi import APIRouter, Body, Depends, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.errors import RecursoNoEncontradoError
from app.models import PedidoProveedor
from app.schemas.pedido import PedidoCreate, PedidoRecibirRequest, PedidoResponse
from app.services.pedido_service import cancelar_pedido, crear_pedido, recibir_pedido

router = APIRouter(prefix="/pedidos", tags=["Pedidos a Proveedor"])


@router.get("", response_model=list[PedidoResponse])
def listar_pedidos(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    return db.scalars(
        select(PedidoProveedor)
        .options(selectinload(PedidoProveedor.detalles))
        .order_by(PedidoProveedor.id.desc())
        .offset(skip)
        .limit(limit)
    ).all()


@router.get("/{pedido_id}", response_model=PedidoResponse)
def obtener_pedido(pedido_id: int, db: Session = Depends(get_db)):
    pedido = db.scalar(
        select(PedidoProveedor)
        .options(selectinload(PedidoProveedor.detalles))
        .where(PedidoProveedor.id == pedido_id)
    )
    if pedido is None:
        raise RecursoNoEncontradoError(f"Pedido {pedido_id} no encontrado.")
    return pedido


@router.post("", response_model=PedidoResponse, status_code=status.HTTP_201_CREATED)
def crear_pedido_endpoint(data: PedidoCreate, db: Session = Depends(get_db)):
    return crear_pedido(db, data)


@router.post("/{pedido_id}/recibir", response_model=PedidoResponse)
def recibir_pedido_endpoint(
    pedido_id: int,
    data: PedidoRecibirRequest | None = Body(default=None),
    db: Session = Depends(get_db),
):
    fecha_entrega = data.fecha_entrega_real if data is not None else None
    return recibir_pedido(db, pedido_id, fecha_entrega_real=fecha_entrega)


@router.post("/{pedido_id}/cancelar", response_model=PedidoResponse)
def cancelar_pedido_endpoint(pedido_id: int, db: Session = Depends(get_db)):
    return cancelar_pedido(db, pedido_id)
