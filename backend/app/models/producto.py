from decimal import Decimal

from sqlalchemy import Boolean, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Producto(Base):
    __tablename__ = "producto"
    __table_args__ = {"mysql_charset": "utf8mb4", "mysql_engine": "InnoDB"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    sku: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    nombre: Mapped[str] = mapped_column(String(150), nullable=False)
    categoria_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("categoria.id"), index=True, nullable=False
    )
    proveedor_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("proveedor.id"), index=True, nullable=False
    )
    precio_venta: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    costo_unitario: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    stock_minimo: Mapped[int] = mapped_column(Integer, default=10, nullable=False)
    activo: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    categoria = relationship("Categoria", back_populates="productos")
    proveedor = relationship("Proveedor", back_populates="productos")
    inventarios = relationship("Inventario", back_populates="producto")
    detalles_venta = relationship("DetalleVenta", back_populates="producto")
    detalles_pedido = relationship("DetallePedido", back_populates="producto")

    def __repr__(self) -> str:
        return f"<Producto(id={self.id}, sku={self.sku!r}, nombre={self.nombre!r})>"
