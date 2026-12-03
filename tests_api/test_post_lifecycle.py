"""Ciclo de vida de un post: se crea, se actualiza y se elimina usando el id del POST.

El post lo crea la fixture created_post (tests_api/conftest.py) con datos de Faker.
"""

import pytest
import requests

from utils import config
from utils.validaciones_api import validar_respuesta


@pytest.mark.api
@pytest.mark.e2e
def test_post_creado_tiene_id(created_post):
    """El POST de la fixture devuelve un id nuevo y los datos generados con Faker."""
    assert created_post["id"] == 101, f"Id inesperado: {created_post['id']}"
    assert created_post["title"] != "", "El post se creó sin título"


@pytest.mark.api
@pytest.mark.e2e
def test_actualizar_post_creado(post_by_id_url, created_post):
    """PATCH sobre el post recién creado, usando el id que devolvió el POST."""
    r = requests.patch(post_by_id_url(created_post["id"]),
                       json={"title": "Título actualizado por QA"}, timeout=config.TIMEOUT_API)

    # Como JSONPlaceholder no guardó el post, la respuesta trae solo el campo enviado
    actualizado = validar_respuesta(r, 200, {"title"})
    assert actualizado["title"] == "Título actualizado por QA"


@pytest.mark.api
@pytest.mark.e2e
def test_eliminar_post_creado(post_by_id_url, created_post):
    """DELETE sobre el post recién creado devuelve 200."""
    r = requests.delete(post_by_id_url(created_post["id"]), timeout=config.TIMEOUT_API)

    validar_respuesta(r, 200)
