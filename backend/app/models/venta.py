from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

ESTADOS_VENTA = ("completada", "anulada")


class Venta(Base):
    __tablename__ = "venta"
    __table_args__ = {"mysql_charset": "utf8mb4", "mysql_engine": "InnoDB"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    sucursal_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("sucursal.id"), index=True, nullable=False
    )
    cliente_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("cliente.id"), index=True, nullable=True
    )
    fecha: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        index=True,
        nullable=False,
    )
    total: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    estado: Mapped[str] = mapped_column(String(20), default="completada", nullable=False)

    sucursal = relationship("Sucursal", back_populates="ventas")
    cliente = relationship("Cliente", back_populates="ventas")
    detalles = relationship("DetalleVenta", back_populates="venta", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Venta(id={self.id}, total={self.total}, estado={self.estado!r})>"


class DetalleVenta(Base):
    __tablename__ = "detalle_venta"
    __table_args__ = {"mysql_charset": "utf8mb4", "mysql_engine": "InnoDB"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    venta_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("venta.id"), index=True, nullable=False
    )
    producto_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("producto.id"), index=True, nullable=False
    )
    cantidad: Mapped[int] = mapped_column(Integer, nullable=False)
    precio_unitario: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    costo_unitario: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)

    venta = relationship("Venta", back_populates="detalles")
    producto = relationship("Producto", back_populates="detalles_venta")

    def __repr__(self) -> str:
        return (
            f"<DetalleVenta(id={self.id}, venta_id={self.venta_id}, "
            f"producto_id={self.producto_id}, cantidad={self.cantidad})>"
        )
