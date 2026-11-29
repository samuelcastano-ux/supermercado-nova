from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

ESTADOS_PEDIDO = ("pendiente", "entregado", "cancelado")


class PedidoProveedor(Base):
    __tablename__ = "pedido_proveedor"
    __table_args__ = {"mysql_charset": "utf8mb4", "mysql_engine": "InnoDB"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    proveedor_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("proveedor.id"), index=True, nullable=False
    )
    sucursal_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("sucursal.id"), index=True, nullable=False
    )
    fecha_pedido: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    fecha_esperada: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    fecha_entrega_real: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    estado: Mapped[str] = mapped_column(String(20), default="pendiente", nullable=False)

    proveedor = relationship("Proveedor", back_populates="pedidos")
    sucursal = relationship("Sucursal", back_populates="pedidos")
    detalles = relationship("DetallePedido", back_populates="pedido", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<PedidoProveedor(id={self.id}, estado={self.estado!r})>"


class DetallePedido(Base):
    __tablename__ = "detalle_pedido"
    __table_args__ = {"mysql_charset": "utf8mb4", "mysql_engine": "InnoDB"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    pedido_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("pedido_proveedor.id"), index=True, nullable=False
    )
    producto_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("producto.id"), index=True, nullable=False
    )
    cantidad: Mapped[int] = mapped_column(Integer, nullable=False)

    pedido = relationship("PedidoProveedor", back_populates="detalles")
    producto = relationship("Producto", back_populates="detalles_pedido")

    def __repr__(self) -> str:
        return (
            f"<DetallePedido(id={self.id}, pedido_id={self.pedido_id}, "
            f"producto_id={self.producto_id}, cantidad={self.cantidad})>"
        )
