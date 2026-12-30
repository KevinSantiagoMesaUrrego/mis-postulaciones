"""Rutas de la API."""

from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import estadisticas
from app.database import Base, engine, get_db
from app.models import Estado, Postulacion
from app.schemas import (
    CambioEstado,
    Estadisticas,
    PostulacionEntrada,
    PostulacionSalida,
)

STATIC = Path(__file__).parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Crea las tablas que falten cuando arranca la aplicación."""
    Base.metadata.create_all(engine)
    yield


app = FastAPI(title="Mis postulaciones", version="0.1.0", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=STATIC), name="static")

BaseDatos = Annotated[Session, Depends(get_db)]


def buscar(postulacion_id: int, db: BaseDatos) -> Postulacion:
    """Devuelve la postulación o responde 404 si no existe."""
    postulacion = db.get(Postulacion, postulacion_id)
    if postulacion is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Postulación no encontrada")
    return postulacion


Encontrada = Annotated[Postulacion, Depends(buscar)]


@app.get("/", include_in_schema=False)
def inicio():
    return FileResponse(STATIC / "index.html")


@app.get("/api/postulaciones", response_model=list[PostulacionSalida])
def listar(db: BaseDatos, estado: Estado | None = None):
    consulta = select(Postulacion).order_by(
        Postulacion.fecha.desc(), Postulacion.id.desc()
    )
    if estado is not None:
        consulta = consulta.where(Postulacion.estado == estado)
    return db.scalars(consulta).all()


@app.post(
    "/api/postulaciones",
    response_model=PostulacionSalida,
    status_code=status.HTTP_201_CREATED,
)
def crear(datos: PostulacionEntrada, db: BaseDatos):
    postulacion = Postulacion(**datos.model_dump())
    db.add(postulacion)
    db.commit()
    return postulacion


@app.get("/api/postulaciones/{postulacion_id}", response_model=PostulacionSalida)
def ver(postulacion: Encontrada):
    return postulacion


@app.put("/api/postulaciones/{postulacion_id}", response_model=PostulacionSalida)
def reemplazar(postulacion: Encontrada, datos: PostulacionEntrada, db: BaseDatos):
    for campo, valor in datos.model_dump().items():
        setattr(postulacion, campo, valor)
    db.commit()
    return postulacion


@app.patch(
    "/api/postulaciones/{postulacion_id}/estado", response_model=PostulacionSalida
)
def cambiar_estado(postulacion: Encontrada, datos: CambioEstado, db: BaseDatos):
    postulacion.estado = datos.estado
    db.commit()
    return postulacion


@app.delete(
    "/api/postulaciones/{postulacion_id}", status_code=status.HTTP_204_NO_CONTENT
)
def eliminar(postulacion: Encontrada, db: BaseDatos):
    db.delete(postulacion)
    db.commit()


@app.get("/api/estadisticas", response_model=Estadisticas)
def ver_estadisticas(db: BaseDatos):
    return estadisticas.calcular(db.scalars(select(Postulacion)).all())
