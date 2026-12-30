import pytest

URL = "/api/postulaciones"


def crear(cliente, **cambios):
    datos = {
        "empresa": "Acme",
        "cargo": "Full stack junior",
        "portal": "LinkedIn",
        "fecha": "2027-01-10",
    } | cambios
    respuesta = cliente.post(URL, json=datos)
    assert respuesta.status_code == 201
    return respuesta.json()


def test_crear_y_consultar(cliente):
    creada = crear(cliente)

    assert creada["estado"] == "postulado"
    assert cliente.get(f"{URL}/{creada['id']}").json() == creada


@pytest.mark.parametrize(
    "cambio",
    [{"empresa": "   "}, {"fecha": "ayer"}, {"estado": "inventado"}],
)
def test_rechaza_datos_invalidos(cliente, cambio):
    datos = {"empresa": "Acme", "cargo": "Dev", "portal": "Magneto"} | cambio

    assert cliente.post(URL, json=datos).status_code == 422
    assert cliente.get(URL).json() == []


def test_lista_las_mas_recientes_primero(cliente):
    crear(cliente, empresa="Vieja", fecha="2027-01-01")
    crear(cliente, empresa="Nueva", fecha="2027-02-01")

    assert [p["empresa"] for p in cliente.get(URL).json()] == ["Nueva", "Vieja"]


def test_filtra_por_estado(cliente):
    crear(cliente)
    crear(cliente, empresa="Globex", estado="entrevista")

    lista = cliente.get(URL, params={"estado": "entrevista"}).json()

    assert [p["empresa"] for p in lista] == ["Globex"]


def test_reemplazar(cliente):
    creada = crear(cliente)
    nueva = creada | {"empresa": "Initech", "notas": "Llamar el lunes"}

    assert cliente.put(f"{URL}/{creada['id']}", json=nueva).json() == nueva
    assert cliente.get(f"{URL}/{creada['id']}").json() == nueva


def test_cambiar_estado(cliente):
    creada = crear(cliente)

    cliente.patch(f"{URL}/{creada['id']}/estado", json={"estado": "oferta"})

    assert cliente.get(f"{URL}/{creada['id']}").json()["estado"] == "oferta"


def test_eliminar(cliente):
    creada = crear(cliente)

    assert cliente.delete(f"{URL}/{creada['id']}").status_code == 204
    assert cliente.get(f"{URL}/{creada['id']}").status_code == 404


def test_postulacion_inexistente(cliente):
    assert cliente.get(f"{URL}/999").status_code == 404


def test_estadisticas(cliente):
    crear(cliente)
    crear(cliente, estado="rechazado")
    crear(cliente, estado="entrevista", portal="Magneto")

    resumen = cliente.get("/api/estadisticas").json()

    assert resumen["total"] == 3
    assert resumen["por_estado"]["entrevista"] == 1
    assert resumen["por_estado"]["oferta"] == 0
    assert resumen["por_portal"] == {"LinkedIn": 2, "Magneto": 1}
    assert resumen["tasa_respuesta"] == 66.7


def test_estadisticas_sin_datos(cliente):
    assert cliente.get("/api/estadisticas").json()["tasa_respuesta"] == 0


def test_pagina_principal(cliente):
    respuesta = cliente.get("/")

    assert respuesta.status_code == 200
    assert "Mis postulaciones" in respuesta.text
