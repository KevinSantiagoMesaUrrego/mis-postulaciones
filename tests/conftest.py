import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app


@pytest.fixture
def cliente():
    """Cliente con una base vacía en memoria: no toca tus datos reales."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    Sesion = sessionmaker(bind=engine)

    def base_de_prueba():
        with Sesion() as db:
            yield db

    app.dependency_overrides[get_db] = base_de_prueba
    yield TestClient(app)
    app.dependency_overrides.clear()
    engine.dispose()
