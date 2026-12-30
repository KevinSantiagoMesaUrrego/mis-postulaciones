"""Forma y validación de los datos que entran y salen de la API."""

from datetime import date
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.models import Estado


def texto(maximo: int, minimo: int = 1):
    """Texto sin espacios sobrantes y con una longitud controlada."""
    return Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=minimo, max_length=maximo),
    ]


class PostulacionEntrada(BaseModel):
    """Datos para crear una postulación o reemplazar una existente."""

    empresa: texto(120)
    cargo: texto(120)
    portal: texto(60)
    fecha: date = Field(default_factory=date.today)
    estado: Estado = Estado.POSTULADO
    notas: texto(1000, minimo=0) = ""


class CambioEstado(BaseModel):
    estado: Estado


class PostulacionSalida(PostulacionEntrada):
    model_config = ConfigDict(from_attributes=True)

    id: int


class Estadisticas(BaseModel):
    total: int
    por_estado: dict[str, int]
    por_portal: dict[str, int]
    tasa_respuesta: float
