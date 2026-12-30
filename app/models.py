"""Tablas de la base de datos."""

from datetime import date
from enum import StrEnum

from sqlalchemy import Enum, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Estado(StrEnum):
    POSTULADO = "postulado"
    ENTREVISTA = "entrevista"
    PRUEBA_TECNICA = "prueba_tecnica"
    OFERTA = "oferta"
    RECHAZADO = "rechazado"


class Postulacion(Base):
    __tablename__ = "postulaciones"

    id: Mapped[int] = mapped_column(primary_key=True)
    empresa: Mapped[str] = mapped_column(String(120))
    cargo: Mapped[str] = mapped_column(String(120))
    portal: Mapped[str] = mapped_column(String(60))
    fecha: Mapped[date]
    estado: Mapped[Estado] = mapped_column(
        Enum(Estado, native_enum=False, length=20), default=Estado.POSTULADO
    )
    notas: Mapped[str] = mapped_column(String(1000), default="")
