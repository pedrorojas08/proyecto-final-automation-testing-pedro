"""Fixtures compartidas por las pruebas de API."""

import pytest

from utils.api_client import ApiClient


@pytest.fixture(scope="session")
def api():
    """Cliente de JSONPlaceholder, compartido por todas las pruebas de API de la ejecución."""
    cliente = ApiClient()
    yield cliente
    cliente.cerrar()
