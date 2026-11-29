from sqlalchemy import ForeignKey, Integer, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Inventario(Base):
    __tablename__ = "inventario"
    __table_args__ = (
        UniqueConstraint("sucursal_id", "producto_id", name="uq_inventario_sucursal_producto"),
        {"mysql_charset": "utf8mb4", "mysql_engine": "InnoDB"},
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    sucursal_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("sucursal.id"), index=True, nullable=False
    )
    producto_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("producto.id"), index=True, nullable=False
    )
    cantidad: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    sucursal = relationship("Sucursal", back_populates="inventarios")
    producto = relationship("Producto", back_populates="inventarios")
    movimientos = relationship("MovimientoInventario", back_populates="inventario")

    def __repr__(self) -> str:
        return (
            f"<Inventario(id={self.id}, sucursal_id={self.sucursal_id}, "
            f"producto_id={self.producto_id}, cantidad={self.cantidad})>"
        )
