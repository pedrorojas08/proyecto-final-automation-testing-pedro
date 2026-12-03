"""Casos de prueba del login y del cierre de sesión de SauceDemo.

Los usuarios y los resultados esperados se leen de datos/login.csv.
"""

import logging

import pytest

from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from utils import config
from utils.lector_datos import casos_login

logger = logging.getLogger(__name__)

pytestmark = pytest.mark.ui


@pytest.mark.smoke
@pytest.mark.parametrize("caso", casos_login("exito"))
def test_login_exitoso(driver, caso):
    """Un usuario válido ingresa y es redirigido al inventario."""
    LoginPage(driver).abrir().login_completo(caso["usuario"], caso["clave"])

    # Espera explícita de la redirección al inventario
    inventario = InventoryPage(driver).esperar_carga()

    assert "/inventory.html" in driver.current_url, "No se redirigió al inventario"
    assert driver.title == "Swag Labs", f"Título inesperado: {driver.title}"
    assert inventario.obtener_titulo() == "Products", "No aparece el título 'Products'"
    logger.info("Login exitoso con '%s', URL actual: %s", caso["usuario"], driver.current_url)


@pytest.mark.negativo
@pytest.mark.parametrize("caso", casos_login("error"))
def test_login_fallido(driver, caso):
    """Con credenciales inválidas se muestra el error esperado y no se ingresa al sitio."""
    login = LoginPage(driver).abrir().login_completo(caso["usuario"], caso["clave"])

    mensaje = login.obtener_mensaje_error()

    assert mensaje == caso["mensaje_esperado"], (
        f"Mensaje inesperado.\nEsperado: {caso['mensaje_esperado']}\nObtenido: {mensaje}"
    )
    assert "/inventory.html" not in driver.current_url, "Ingresó al inventario con datos inválidos"
    assert login.esta_formulario_visible(), "El formulario de login ya no está visible"


def test_cerrar_sesion(driver):
    """Después de cerrar sesión se vuelve al login y no se puede entrar al inventario."""
    LoginPage(driver).abrir().login_completo()
    InventoryPage(driver).esperar_carga().cerrar_sesion()

    login = LoginPage(driver)
    assert login.esta_formulario_visible(), "No se volvió a la pantalla de login"
    assert driver.current_url == config.BASE_URL, f"URL inesperada: {driver.current_url}"

    # Sin sesión, entrar directo al inventario debe mostrar un error
    driver.get(config.BASE_URL + "inventory.html")
    mensaje = login.obtener_mensaje_error()
    assert "You can only access '/inventory.html' when you are logged in" in mensaje, (
        f"Mensaje inesperado al entrar sin sesión: {mensaje}"
    )
