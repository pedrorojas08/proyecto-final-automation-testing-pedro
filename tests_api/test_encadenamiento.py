"""Peticiones encadenadas: cada una usa un dato de la respuesta anterior."""

import logging

import pytest
import requests

from utils import config
from utils.validaciones_api import validar_respuesta

logger = logging.getLogger(__name__)


@pytest.mark.api
@pytest.mark.e2e
def test_usuario_sus_posts_y_comentarios(users_url, post_by_id_url):
    """Usuario -> sus posts -> comentarios del primer post."""
    # 1. Obtener un usuario
    r = requests.get(f"{users_url}/1", timeout=config.TIMEOUT_API)
    usuario = validar_respuesta(r, 200, {"id", "name", "username", "email"})

    # 2. Con el id del usuario, obtener sus posts
    r = requests.get(f"{users_url}/{usuario['id']}/posts", timeout=config.TIMEOUT_API)
    posts = validar_respuesta(r, 200, {"userId", "id", "title", "body"})
    assert len(posts) > 0, f"El usuario {usuario['username']} no tiene posts"
    assert all(post["userId"] == usuario["id"] for post in posts), "Hay posts de otro usuario"

    # 3. Con el id del primer post, obtener sus comentarios
    primer_post = posts[0]
    r = requests.get(post_by_id_url(primer_post["id"]) + "/comments", timeout=config.TIMEOUT_API)
    comentarios = validar_respuesta(r, 200, {"postId", "id", "name", "email", "body"})
    assert len(comentarios) > 0, "El post no tiene comentarios"
    assert all(c["postId"] == primer_post["id"] for c in comentarios), "Hay comentarios de otro post"

    logger.info("Usuario %s: %d posts, %d comentarios en el post %s",
                usuario["username"], len(posts), len(comentarios), primer_post["id"])


@pytest.mark.api
@pytest.mark.e2e
def test_crear_post_para_usuario_existente(users_url, posts_url):
    """Se elige un usuario de la API y se crea un post a su nombre."""
    # 1. Obtener la lista de usuarios y elegir el último
    r = requests.get(users_url, timeout=config.TIMEOUT_API)
    usuario = validar_respuesta(r, 200, {"id", "name"})[-1]

    # 2. Crear un post para ese usuario
    payload = {"title": f"Post de {usuario['name']}", "body": "Flujo encadenado", "userId": usuario["id"]}
    r = requests.post(posts_url, json=payload, timeout=config.TIMEOUT_API)
    creado = validar_respuesta(r, 201, {"userId", "id", "title", "body"})
    assert creado["userId"] == usuario["id"], "El post no quedó asociado al usuario elegido"

    # 3. Consultar el autor del post usando el userId de la respuesta
    r = requests.get(f"{users_url}/{creado['userId']}", timeout=config.TIMEOUT_API)
    autor = validar_respuesta(r, 200, {"id", "username"})
    assert autor["username"] == usuario["username"]
