"""Pruebas de la API JSONPlaceholder sobre /posts: GET, POST, PUT, PATCH y DELETE.

JSONPlaceholder es una API de práctica: responde como una real pero no guarda los cambios.
"""

import pytest
import requests

from utils import config
from utils.datos import leer_json
from utils.validaciones_api import validar_respuesta

CAMPOS_POST = {"userId", "id", "title", "body"}
TOTAL_POSTS = 100
POSTS_NUEVOS = leer_json("posts_nuevos.json")


@pytest.mark.api
@pytest.mark.smoke
def test_get_todos_los_posts(posts_url):
    """GET /posts devuelve 200 y los 100 posts con todos sus campos."""
    r = requests.get(posts_url, timeout=config.TIMEOUT_API)

    posts = validar_respuesta(r, 200, CAMPOS_POST)
    assert len(posts) == TOTAL_POSTS, f"Se esperaban {TOTAL_POSTS} posts y llegaron {len(posts)}"

    ids = [post["id"] for post in posts]
    assert len(ids) == len(set(ids)), "Hay posts con el id repetido"


@pytest.mark.api
@pytest.mark.parametrize("post_id", [1, 50, 100])
def test_get_post_por_id(post_by_id_url, post_id):
    """GET /posts/{id} devuelve el post pedido."""
    r = requests.get(post_by_id_url(post_id), timeout=config.TIMEOUT_API)

    post = validar_respuesta(r, 200, CAMPOS_POST)
    assert post["id"] == post_id, f"Se pidió el post {post_id} y llegó el {post['id']}"
    assert isinstance(post["title"], str) and post["title"] != "", "El post no tiene título"


@pytest.mark.api
@pytest.mark.parametrize("user_id", [1, 7])
def test_filtrar_posts_por_usuario(posts_url, user_id):
    """GET /posts?userId=N devuelve solo los posts de ese usuario."""
    r = requests.get(posts_url, params={"userId": user_id}, timeout=config.TIMEOUT_API)

    posts = validar_respuesta(r, 200, CAMPOS_POST)
    assert len(posts) > 0, f"El usuario {user_id} no tiene posts"
    assert all(post["userId"] == user_id for post in posts), "Hay posts de otro usuario"


@pytest.mark.api
@pytest.mark.negativo
@pytest.mark.parametrize("ruta", ["/posts/0", "/posts/99999", "/ruta-que-no-existe"])
def test_recurso_inexistente(ruta):
    """Pedir algo que no existe devuelve 404 y un cuerpo vacío."""
    r = requests.get(config.API_BASE_URL + ruta, timeout=config.TIMEOUT_API)

    cuerpo = validar_respuesta(r, 404)
    assert cuerpo == {}, f"El cuerpo debería estar vacío: {cuerpo}"


@pytest.mark.api
@pytest.mark.smoke
@pytest.mark.parametrize("payload", POSTS_NUEVOS, ids=[p["title"] for p in POSTS_NUEVOS])
def test_crear_post(posts_url, payload):
    """POST /posts devuelve 201 con los mismos datos enviados y un id nuevo."""
    r = requests.post(posts_url, json=payload, timeout=config.TIMEOUT_API)

    creado = validar_respuesta(r, 201, CAMPOS_POST)
    assert creado["title"] == payload["title"]
    assert creado["body"] == payload["body"]
    assert creado["userId"] == payload["userId"]
    assert creado["id"] == TOTAL_POSTS + 1, f"Id inesperado: {creado['id']}"


@pytest.mark.api
def test_put_post(post_by_id_url):
    """PUT /posts/1 reemplaza el post completo."""
    payload = {"id": 1, "title": "Título actualizado", "body": "Cuerpo actualizado", "userId": 1}
    r = requests.put(post_by_id_url(1), json=payload, timeout=config.TIMEOUT_API)

    actualizado = validar_respuesta(r, 200, CAMPOS_POST)
    assert actualizado == payload, f"PUT no actualizó el post: {actualizado}"


@pytest.mark.api
def test_patch_post(post_by_id_url):
    """PATCH /posts/1 cambia solo el título y deja el resto igual."""
    original = requests.get(post_by_id_url(1), timeout=config.TIMEOUT_API).json()

    r = requests.patch(post_by_id_url(1), json={"title": "Solo cambia el título"},
                       timeout=config.TIMEOUT_API)

    actualizado = validar_respuesta(r, 200, CAMPOS_POST)
    assert actualizado["title"] == "Solo cambia el título"
    assert actualizado["body"] == original["body"], "PATCH no debería cambiar el cuerpo"


@pytest.mark.api
@pytest.mark.smoke
def test_delete_post(post_by_id_url):
    """DELETE /posts/1 devuelve 200 y un cuerpo vacío."""
    r = requests.delete(post_by_id_url(1), timeout=config.TIMEOUT_API)

    cuerpo = validar_respuesta(r, 200)
    assert cuerpo == {}, f"El cuerpo debería estar vacío: {cuerpo}"
