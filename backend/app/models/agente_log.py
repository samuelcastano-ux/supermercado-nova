from datetime import datetime, timezone

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class AgenteLog(Base):
    __tablename__ = "agente_log"
    __table_args__ = {"mysql_charset": "utf8mb4", "mysql_engine": "InnoDB"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    agente: Mapped[str] = mapped_column(String(80), index=True, nullable=False)
    consulta: Mapped[str] = mapped_column(Text, nullable=False)
    resumen_respuesta: Mapped[str] = mapped_column(Text, nullable=False)
    fecha: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        index=True,
        nullable=False,
    )

    def __repr__(self) -> str:
        return f"<AgenteLog(id={self.id}, agente={self.agente!r})>"
