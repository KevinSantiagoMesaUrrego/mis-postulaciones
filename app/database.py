"""Conexión a la base de datos."""

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./postulaciones.db")

# SQLite solo permite usar la conexión en el hilo que la creó.
# FastAPI usa varios hilos, así que se desactiva esa restricción.
opciones = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=opciones)
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    """Clase de la que heredan todas las tablas."""


def get_db():
    """Abre una sesión por petición y la cierra al terminar."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
