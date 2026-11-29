from sqlalchemy import Boolean, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Sucursal(Base):
    __tablename__ = "sucursal"
    __table_args__ = {"mysql_charset": "utf8mb4", "mysql_engine": "InnoDB"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    nombre: Mapped[str] = mapped_column(String(100), nullable=False)
    ciudad: Mapped[str] = mapped_column(String(100), nullable=False)
    activa: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    inventarios = relationship("Inventario", back_populates="sucursal")
    ventas = relationship("Venta", back_populates="sucursal")
    pedidos = relationship("PedidoProveedor", back_populates="sucursal")

    def __repr__(self) -> str:
        return f"<Sucursal(id={self.id}, nombre={self.nombre!r})>"
