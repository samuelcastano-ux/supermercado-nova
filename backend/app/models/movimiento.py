from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

TIPOS_MOVIMIENTO = ("venta", "reposicion", "ajuste")


class MovimientoInventario(Base):
    __tablename__ = "movimiento_inventario"
    __table_args__ = {"mysql_charset": "utf8mb4", "mysql_engine": "InnoDB"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    inventario_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("inventario.id"), index=True, nullable=False
    )
    tipo: Mapped[str] = mapped_column(String(20), index=True, nullable=False)
    cantidad: Mapped[int] = mapped_column(Integer, nullable=False)
    fecha: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        index=True,
        nullable=False,
    )
    referencia: Mapped[str] = mapped_column(String(100), nullable=False)

    inventario = relationship("Inventario", back_populates="movimientos")

    def __repr__(self) -> str:
        return (
            f"<MovimientoInventario(id={self.id}, tipo={self.tipo!r}, "
            f"cantidad={self.cantidad})>"
        )
