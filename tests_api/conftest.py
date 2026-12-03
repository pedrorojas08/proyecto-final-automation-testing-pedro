"""Fixtures de las pruebas de API: URLs de JSONPlaceholder y un post creado para encadenar."""

import pytest
import requests
from faker import Faker

from utils import config

BASE = config.API_BASE_URL
fake = Faker()


@pytest.fixture(scope="module")
def posts_url():
    return f"{BASE}/posts"


@pytest.fixture(scope="module")
def post_by_id_url():
    """Devuelve una función que arma la URL de un post a partir de su id."""
    def _get_url(post_id):
        return f"{BASE}/posts/{post_id}"
    return _get_url


@pytest.fixture(scope="module")
def users_url():
    return f"{BASE}/users"


@pytest.fixture(scope="module")
def created_post(posts_url):
    """Crea un post con datos de Faker y lo devuelve para usarlo en otros tests."""
    payload = {"title": fake.sentence(), "body": fake.text(), "userId": 1}
    respuesta = requests.post(posts_url, json=payload, timeout=config.TIMEOUT_API)
    assert respuesta.status_code == 201, "No se pudo crear el post para el test"
    return respuesta.json()
