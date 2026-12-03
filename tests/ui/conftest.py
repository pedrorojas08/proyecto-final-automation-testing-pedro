"""Fixtures compartidas por las pruebas de UI."""

import pytest

from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage


@pytest.fixture
def inventario(driver):
    """Inicia sesión con el usuario estándar y devuelve la página de inventario."""
    LoginPage(driver).abrir().login_completo()
    return InventoryPage(driver).esperar_carga()
