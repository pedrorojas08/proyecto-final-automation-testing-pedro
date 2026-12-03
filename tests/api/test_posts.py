"""Pruebas de la API JSONPlaceholder sobre el recurso /posts (GET, POST, PUT, PATCH, DELETE).

JSONPlaceholder es una API de práctica: responde como una API real, pero no guarda
los cambios. Por eso las pruebas validan la respuesta de cada petición.
"""

import logging

import pytest

from utils.lector_datos import leer_json
from utils.validaciones import ESTRUCTURA_POST, validar_estructura

logger = logging.getLogger(__name__)

pytestmark = pytest.mark.api

TOTAL_POSTS = 100


def casos_posts_nuevos():
    """Posts a crear, leídos de datos/posts_nuevos.json."""
    return [pytest.param(caso["datos"], id=caso["caso"]) for caso in leer_json("posts_nuevos.json")]


# ---------- GET ----------

@pytest.mark.smoke
def test_listar_posts(api):
    """GET /posts devuelve 200 y la lista completa de posts con la estructura correcta."""
    respuesta = api.get("/posts")

    assert respuesta.status_code == 200, f"Código inesperado: {respuesta.status_code}"
    assert "application/json" in respuesta.headers["Content-Type"]

    posts = respuesta.json()
    assert isinstance(posts, list), "La respuesta debería ser una lista"
    assert len(posts) == TOTAL_POSTS, f"Se esperaban {TOTAL_POSTS} posts y llegaron {len(posts)}"
    for post in posts:
        validar_estructura(post, ESTRUCTURA_POST)

    ids = [post["id"] for post in posts]
    assert len(ids) == len(set(ids)), "Hay posts con el id repetido"


@pytest.mark.parametrize("post_id", [1, 50, 100])
def test_obtener_post_por_id(api, post_id):
    """GET /posts/{id} devuelve 200 y el post pedido."""
    respuesta = api.get(f"/posts/{post_id}")

    assert respuesta.status_code == 200, f"Código inesperado: {respuesta.status_code}"
    post = respuesta.json()
    validar_estructura(post, ESTRUCTURA_POST)
    assert post["id"] == post_id, f"Se pidió el post {post_id} y llegó el {post['id']}"
    assert post["title"].strip() != "", "El post no tiene título"


@pytest.mark.parametrize("user_id", [1, 7])
def test_filtrar_posts_por_usuario(api, user_id):
    """GET /posts?userId=N devuelve solo los posts de ese usuario."""
    respuesta = api.get("/posts", params={"userId": user_id})

    assert respuesta.status_code == 200
    posts = respuesta.json()
    assert len(posts) > 0, f"El usuario {user_id} no tiene posts"
    assert all(post["userId"] == user_id for post in posts), "Hay posts de otro usuario"
    logger.info("El usuario %s tiene %d posts", user_id, len(posts))


@pytest.mark.negativo
@pytest.mark.parametrize("ruta", ["/posts/0", "/posts/99999", "/ruta-que-no-existe"])
def test_recurso_inexistente_devuelve_404(api, ruta):
    """Pedir un recurso que no existe devuelve 404 y un cuerpo vacío."""
    respuesta = api.get(ruta)

    assert respuesta.status_code == 404, f"Se esperaba 404 y llegó {respuesta.status_code}"
    assert respuesta.json() == {}, f"El cuerpo debería estar vacío: {respuesta.text}"


# ---------- POST ----------

@pytest.mark.smoke
@pytest.mark.parametrize("datos", casos_posts_nuevos())
def test_crear_post(api, datos):
    """POST /posts devuelve 201, los mismos datos enviados y un id nuevo."""
    respuesta = api.post("/posts", datos)

    assert respuesta.status_code == 201, f"Código inesperado: {respuesta.status_code}"
    creado = respuesta.json()
    validar_estructura(creado, ESTRUCTURA_POST)
    for campo, valor in datos.items():
        assert creado[campo] == valor, f"'{campo}' no coincide: {creado[campo]!r} != {valor!r}"
    # La API asigna el siguiente id libre
    assert creado["id"] == TOTAL_POSTS + 1, f"Id inesperado para el post creado: {creado['id']}"
    logger.info("Post creado con id %s", creado["id"])


# ---------- PUT y PATCH ----------

def test_actualizar_post_completo(api):
    """PUT /posts/1 reemplaza el post y devuelve los datos nuevos."""
    datos = {"id": 1, "title": "Título actualizado", "body": "Cuerpo actualizado", "userId": 1}

    respuesta = api.put("/posts/1", datos)

    assert respuesta.status_code == 200, f"Código inesperado: {respuesta.status_code}"
    assert respuesta.json() == datos, f"Respuesta inesperada: {respuesta.json()}"


def test_actualizar_titulo_post(api):
    """PATCH /posts/1 cambia solo el título y conserva el resto de los campos."""
    original = api.get("/posts/1").json()

    respuesta = api.patch("/posts/1", {"title": "Solo cambia el título"})

    assert respuesta.status_code == 200
    actualizado = respuesta.json()
    assert actualizado["title"] == "Solo cambia el título"
    assert actualizado["body"] == original["body"], "PATCH no debería cambiar el cuerpo"
    assert actualizado["userId"] == original["userId"], "PATCH no debería cambiar el usuario"


# ---------- DELETE ----------

@pytest.mark.smoke
def test_eliminar_post(api):
    """DELETE /posts/1 devuelve 200 y un cuerpo vacío."""
    respuesta = api.delete("/posts/1")

    assert respuesta.status_code == 200, f"Código inesperado: {respuesta.status_code}"
    assert respuesta.json() == {}, f"El cuerpo debería estar vacío: {respuesta.text}"
