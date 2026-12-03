"""Casos de prueba del login y del logout de SauceDemo.

Los usuarios se leen de datos/login.csv.
"""

import logging

import pytest

from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from utils import config
from utils.datos import leer_csv_login

logger = logging.getLogger(__name__)

CASOS_LOGIN = leer_csv_login("login.csv")
LOGINS_VALIDOS = [caso for caso in CASOS_LOGIN if caso[2]]
LOGINS_INVALIDOS = [caso for caso in CASOS_LOGIN if not caso[2]]


@pytest.mark.ui
@pytest.mark.smoke
@pytest.mark.parametrize("usuario, clave, debe_funcionar, mensaje_esperado, descripcion",
                         LOGINS_VALIDOS, ids=[caso[4] for caso in LOGINS_VALIDOS])
def test_login_exitoso(driver, usuario, clave, debe_funcionar, mensaje_esperado, descripcion):
    """Un usuario válido ingresa y es redirigido al inventario."""
    LoginPage(driver).abrir().login_completo(usuario, clave)

    # Espera explícita de la redirección al inventario
    inventario = InventoryPage(driver).esperar_carga()

    assert "/inventory.html" in driver.current_url, "No se redirigió al inventario"
    assert driver.title == "Swag Labs", f"Título inesperado: {driver.title}"
    assert inventario.obtener_titulo() == "Products", "No aparece el título 'Products'"
    logger.info("Login exitoso con '%s'", usuario)


@pytest.mark.ui
@pytest.mark.negativo
@pytest.mark.parametrize("usuario, clave, debe_funcionar, mensaje_esperado, descripcion",
                         LOGINS_INVALIDOS, ids=[caso[4] for caso in LOGINS_INVALIDOS])
def test_login_fallido(driver, usuario, clave, debe_funcionar, mensaje_esperado, descripcion):
    """Con datos inválidos se muestra el error esperado y no se ingresa al sitio."""
    login = LoginPage(driver).abrir().login_completo(usuario, clave)

    assert login.hay_error(), f"No se mostró ningún error para '{descripcion}'"
    mensaje = login.obtener_mensaje_error()
    assert mensaje == mensaje_esperado, f"Se esperaba '{mensaje_esperado}' y apareció '{mensaje}'"
    assert "/inventory.html" not in driver.current_url, "Ingresó al inventario con datos inválidos"


@pytest.mark.ui
def test_logout(usuario_logueado):
    """Después de cerrar sesión se vuelve al login y no se puede entrar al inventario."""
    login = usuario_logueado.hacer_logout()
    driver = usuario_logueado.driver

    assert login.esta_en_login(), "No se volvió a la pantalla de login"
    assert driver.current_url == config.BASE_URL, f"URL inesperada: {driver.current_url}"

    # Sin sesión, entrar directo al inventario tiene que mostrar un error
    driver.get(config.BASE_URL + "inventory.html")
    assert "when you are logged in" in login.obtener_mensaje_error(), "Se pudo entrar sin sesión"
