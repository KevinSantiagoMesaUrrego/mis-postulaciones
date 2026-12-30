"""Cálculos sobre las postulaciones. No depende de la API ni de la base."""

from collections import Counter
from collections.abc import Sequence

from app.models import Estado, Postulacion


def calcular(postulaciones: Sequence[Postulacion]) -> dict:
    """Resume las postulaciones.

    Se considera que una empresa respondió cuando la postulación
    ya no está en estado "postulado". Un rechazo también es respuesta.
    """
    total = len(postulaciones)
    por_estado = Counter(p.estado.value for p in postulaciones)
    por_portal = Counter(p.portal for p in postulaciones)
    respondidas = total - por_estado[Estado.POSTULADO.value]

    return {
        "total": total,
        "por_estado": {e.value: por_estado[e.value] for e in Estado},
        "por_portal": dict(por_portal.most_common()),
        "tasa_respuesta": round(respondidas / total * 100, 1) if total else 0.0,
    }
