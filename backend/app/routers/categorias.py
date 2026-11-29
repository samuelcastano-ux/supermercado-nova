from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.errors import RecursoNoEncontradoError, ReglaNegocioError
from app.models import Categoria, Producto
from app.schemas.categoria import CategoriaCreate, CategoriaResponse, CategoriaUpdate

router = APIRouter(prefix="/categorias", tags=["Categorías"])


@router.get("", response_model=list[CategoriaResponse])
def listar_categorias(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    return db.scalars(select(Categoria).offset(skip).limit(limit)).all()


@router.get("/{categoria_id}", response_model=CategoriaResponse)
def obtener_categoria(categoria_id: int, db: Session = Depends(get_db)):
    categoria = db.get(Categoria, categoria_id)
    if categoria is None:
        raise RecursoNoEncontradoError(f"Categoría {categoria_id} no encontrada.")
    return categoria


@router.post("", response_model=CategoriaResponse, status_code=status.HTTP_201_CREATED)
def crear_categoria(data: CategoriaCreate, db: Session = Depends(get_db)):
    existente = db.scalar(select(Categoria).where(Categoria.nombre == data.nombre))
    if existente is not None:
        raise ReglaNegocioError(
            f"Ya existe una categoría con el nombre '{data.nombre}'.",
            codigo="CATEGORIA_DUPLICADA",
        )
    categoria = Categoria(**data.model_dump())
    db.add(categoria)
    db.commit()
    db.refresh(categoria)
    return categoria


@router.put("/{categoria_id}", response_model=CategoriaResponse)
def actualizar_categoria(
    categoria_id: int, data: CategoriaUpdate, db: Session = Depends(get_db)
):
    categoria = db.get(Categoria, categoria_id)
    if categoria is None:
        raise RecursoNoEncontradoError(f"Categoría {categoria_id} no encontrada.")
    categoria.nombre = data.nombre
    db.commit()
    db.refresh(categoria)
    return categoria


@router.delete("/{categoria_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_categoria(categoria_id: int, db: Session = Depends(get_db)):
    categoria = db.get(Categoria, categoria_id)
    if categoria is None:
        raise RecursoNoEncontradoError(f"Categoría {categoria_id} no encontrada.")
    productos_asociados = (
        db.scalar(select(func.count(Producto.id)).where(Producto.categoria_id == categoria_id))
        or 0
    )
    if productos_asociados > 0:
        raise ReglaNegocioError(
            "No se puede eliminar la categoría porque tiene productos asociados.",
            codigo="CATEGORIA_CON_PRODUCTOS",
        )
    db.delete(categoria)
    db.commit()
