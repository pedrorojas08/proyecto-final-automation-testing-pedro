"""Flujos de API encadenados: cada petición usa datos de la respuesta anterior."""

import logging

import pytest

from utils.validaciones import (
    ESTRUCTURA_COMENTARIO,
    ESTRUCTURA_POST,
    ESTRUCTURA_USUARIO,
    validar_estructura,
)

logger = logging.getLogger(__name__)

pytestmark = pytest.mark.api


def test_usuario_sus_posts_y_comentarios(api):
    """Usuario -> sus posts -> comentarios del primer post, encadenando los ids."""
    # 1. Obtener un usuario
    respuesta_usuario = api.get("/users/1")
    assert respuesta_usuario.status_code == 200
    usuario = respuesta_usuario.json()
    validar_estructura(usuario, ESTRUCTURA_USUARIO)

    # 2. Con el id del usuario, obtener sus posts
    respuesta_posts = api.get(f"/users/{usuario['id']}/posts")
    assert respuesta_posts.status_code == 200
    posts = respuesta_posts.json()
    assert len(posts) > 0, f"El usuario {usuario['username']} no tiene posts"
    assert all(post["userId"] == usuario["id"] for post in posts), "Hay posts de otro usuario"

    # 3. Con el id del primer post, obtener sus comentarios
    primer_post = posts[0]
    respuesta_comentarios = api.get(f"/posts/{primer_post['id']}/comments")
    assert respuesta_comentarios.status_code == 200
    comentarios = respuesta_comentarios.json()
    assert len(comentarios) > 0, "El post no tiene comentarios"
    for comentario in comentarios:
        validar_estructura(comentario, ESTRUCTURA_COMENTARIO)
        assert comentario["postId"] == primer_post["id"], "Hay comentarios de otro post"
        assert "@" in comentario["email"], f"Email inválido: {comentario['email']}"

    logger.info(
        "Usuario %s: %d posts; el post %s tiene %d comentarios",
        usuario["username"], len(posts), primer_post["id"], len(comentarios),
    )


def test_crear_post_para_usuario_existente(api):
    """Se obtiene un usuario real, se crea un post a su nombre y se verifica el resultado.

    JSONPlaceholder no guarda los recursos creados: un GET posterior del post nuevo
    devolvería 404. Por eso el encadenamiento usa el usuario obtenido en el paso 1.
    """
    # 1. Obtener la lista de usuarios y elegir el último
    respuesta_usuarios = api.get("/users")
    assert respuesta_usuarios.status_code == 200
    usuario = respuesta_usuarios.json()[-1]

    # 2. Crear un post para ese usuario
    nuevo_post = {
        "title": f"Post de {usuario['name']}",
        "body": "Creado en un flujo encadenado",
        "userId": usuario["id"],
    }
    respuesta_creacion = api.post("/posts", nuevo_post)
    assert respuesta_creacion.status_code == 201
    creado = respuesta_creacion.json()
    validar_estructura(creado, ESTRUCTURA_POST)
    assert creado["userId"] == usuario["id"], "El post no quedó asociado al usuario elegido"
    assert creado["title"] == nuevo_post["title"]

    # 3. Verificar que el autor del post existe consultándolo por su id
    respuesta_autor = api.get(f"/users/{creado['userId']}")
    assert respuesta_autor.status_code == 200
    assert respuesta_autor.json()["username"] == usuario["username"]
    logger.info("Post %s creado para el usuario %s", creado["id"], usuario["username"])
