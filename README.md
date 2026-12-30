# Mis postulaciones

Aplicación web para registrar las vacantes a las que te postulas, seguir el
estado de cada proceso y ver cuántas empresas responden.

## Qué incluye

- API REST para crear, consultar, editar, filtrar y eliminar postulaciones
- Validación de los datos de entrada
- Base de datos SQLite manejada con SQLAlchemy
- Estadísticas: total por estado, por portal y tasa de respuesta
- Página web en HTML, CSS y JavaScript que consume la API
- Pruebas automáticas con pytest, que GitHub Actions ejecuta en cada cambio

## Cómo ejecutarla

Necesitas Python 3.13. En Windows, desde la carpeta del proyecto:

```powershell
py -3.13 -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m uvicorn app.main:app --reload
```

En Linux o macOS usa `python3.13 -m venv .venv` y `.venv/bin/python`.

- Página: http://localhost:8000
- Documentación interactiva de la API: http://localhost:8000/docs

## Pruebas

```powershell
.venv\Scripts\python -m pytest
.venv\Scripts\python -m ruff check .
```

## API

| Método | Ruta | Qué hace |
| --- | --- | --- |
| GET | `/api/postulaciones` | Lista todas. Acepta `?estado=entrevista` |
| POST | `/api/postulaciones` | Crea una |
| GET | `/api/postulaciones/{id}` | Consulta una |
| PUT | `/api/postulaciones/{id}` | Reemplaza sus datos |
| PATCH | `/api/postulaciones/{id}/estado` | Cambia solo el estado |
| DELETE | `/api/postulaciones/{id}` | La elimina |
| GET | `/api/estadisticas` | Devuelve el resumen |

Estados: `postulado`, `entrevista`, `prueba_tecnica`, `oferta`, `rechazado`.

## Estructura

```text
app/
  main.py           rutas de la API
  schemas.py        validación de entradas y salidas
  models.py         tabla de la base de datos
  database.py       conexión
  estadisticas.py   cálculos
  static/           página web
tests/              pruebas
```

## Próximos pasos

- [ ] Mostrar y editar las notas desde la página
- [ ] Registro e inicio de sesión, para que cada persona vea solo lo suyo
- [ ] PostgreSQL y migraciones con Alembic
- [ ] Docker y despliegue en línea

La aplicación todavía no tiene inicio de sesión. Úsala solo en tu computador:
si la publicas así, cualquiera podría ver y borrar los datos.
