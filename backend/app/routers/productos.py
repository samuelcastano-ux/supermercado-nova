from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.errors import RecursoNoEncontradoError, ReglaNegocioError
from app.models import Categoria, DetallePedido, DetalleVenta, Producto, Proveedor
from app.schemas.producto import ProductoCreate, ProductoResponse, ProductoUpdate

router = APIRouter(prefix="/productos", tags=["Productos"])


@router.get("", response_model=list[ProductoResponse])
def listar_productos(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    return db.scalars(select(Producto).offset(skip).limit(limit)).all()


@router.get("/{producto_id}", response_model=ProductoResponse)
def obtener_producto(producto_id: int, db: Session = Depends(get_db)):
    producto = db.get(Producto, producto_id)
    if producto is None:
        raise RecursoNoEncontradoError(f"Producto {producto_id} no encontrado.")
    return producto


@router.post("", response_model=ProductoResponse, status_code=status.HTTP_201_CREATED)
def crear_producto(data: ProductoCreate, db: Session = Depends(get_db)):
    if db.scalar(select(Producto).where(Producto.sku == data.sku)) is not None:
        raise ReglaNegocioError(
            f"Ya existe un producto con el SKU '{data.sku}'.",
            codigo="SKU_DUPLICADO",
        )
    if db.get(Categoria, data.categoria_id) is None:
        raise RecursoNoEncontradoError(f"Categoría {data.categoria_id} no encontrada.")
    if db.get(Proveedor, data.proveedor_id) is None:
        raise RecursoNoEncontradoError(f"Proveedor {data.proveedor_id} no encontrado.")

    producto = Producto(**data.model_dump())
    db.add(producto)
    db.commit()
    db.refresh(producto)
    return producto


@router.put("/{producto_id}", response_model=ProductoResponse)
def actualizar_producto(
    producto_id: int, data: ProductoUpdate, db: Session = Depends(get_db)
):
    producto = db.get(Producto, producto_id)
    if producto is None:
        raise RecursoNoEncontradoError(f"Producto {producto_id} no encontrado.")

    cambios = data.model_dump(exclude_unset=True)
    if "sku" in cambios and cambios["sku"] != producto.sku:
        if db.scalar(select(Producto).where(Producto.sku == cambios["sku"])) is not None:
            raise ReglaNegocioError(
                f"Ya existe un producto con el SKU '{cambios['sku']}'.",
                codigo="SKU_DUPLICADO",
            )
    if "categoria_id" in cambios and db.get(Categoria, cambios["categoria_id"]) is None:
        raise RecursoNoEncontradoError(f"Categoría {cambios['categoria_id']} no encontrada.")
    if "proveedor_id" in cambios and db.get(Proveedor, cambios["proveedor_id"]) is None:
        raise RecursoNoEncontradoError(f"Proveedor {cambios['proveedor_id']} no encontrado.")

    for campo, valor in cambios.items():
        setattr(producto, campo, valor)
    db.commit()
    db.refresh(producto)
    return producto


@router.delete("/{producto_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_producto(producto_id: int, db: Session = Depends(get_db)):
    producto = db.get(Producto, producto_id)
    if producto is None:
        raise RecursoNoEncontradoError(f"Producto {producto_id} no encontrado.")

    ventas_count = (
        db.scalar(select(func.count(DetalleVenta.id)).where(DetalleVenta.producto_id == producto_id))
        or 0
    )
    pedidos_count = (
        db.scalar(
            select(func.count(DetallePedido.id)).where(DetallePedido.producto_id == producto_id)
        )
        or 0
    )
    if ventas_count > 0 or pedidos_count > 0:
        raise ReglaNegocioError(
            "No se puede eliminar el producto porque tiene ventas o pedidos asociados; "
            "considere desactivarlo.",
            codigo="PRODUCTO_CON_REFERENCIAS",
        )

    producto.activo = False
    db.commit()
