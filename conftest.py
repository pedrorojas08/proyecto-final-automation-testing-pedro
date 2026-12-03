"""Configuración común de Pytest: navegador, login, capturas ante fallos y reporte HTML."""

import logging
from datetime import datetime

import pytest

from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from utils import config
from utils.driver_factory import crear_driver

logger = logging.getLogger(__name__)


@pytest.fixture
def driver():
    """Abre un Chrome nuevo para cada test y lo cierra al terminar."""
    navegador = crear_driver()

    yield navegador

    navegador.quit()


@pytest.fixture
def usuario_logueado(driver):
    """Inicia sesión con el usuario estándar y devuelve la página de inventario."""
    LoginPage(driver).abrir().login_completo()
    return InventoryPage(driver).esperar_carga()


@pytest.fixture(autouse=True)
def registrar_test(request):
    """Escribe en el log cuándo empieza y cuándo termina cada test."""
    logger.info("===== INICIO: %s", request.node.name)
    yield
    logger.info("===== FIN: %s", request.node.name)


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Si un test de UI falla, guarda una captura en screenshots/ y la agrega al reporte HTML."""
    resultado = yield
    reporte = resultado.get_result()

    # La descripción del test (su docstring) se muestra en una columna del reporte
    reporte.descripcion = (item.function.__doc__ or "").strip()

    if reporte.when == "call" and reporte.failed:
        logger.error("Test fallido: %s", item.name)
        navegador = item.funcargs.get("driver")
        if navegador is not None:  # los tests de API no usan navegador
            config.CARPETA_SCREENSHOTS.mkdir(exist_ok=True)
            fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
            archivo = config.CARPETA_SCREENSHOTS / f"{item.name}_{fecha}.png"
            navegador.save_screenshot(str(archivo))
            logger.error("URL al fallar: %s. Captura guardada en %s", navegador.current_url, archivo)

            # La imagen se incrusta en el reporte para que se vea en cualquier computadora
            pytest_html = item.config.pluginmanager.getplugin("html")
            extras = getattr(reporte, "extras", [])
            extras.append(pytest_html.extras.png(navegador.get_screenshot_as_base64(), archivo.name))
            reporte.extras = extras


def pytest_html_report_title(report):
    report.title = "Proyecto Final - Pruebas de SauceDemo y JSONPlaceholder"


def pytest_html_results_table_header(cells):
    """Agrega la columna 'Descripción' después del nombre del test."""
    cells.insert(2, "<th>Descripción</th>")


def pytest_html_results_table_row(report, cells):
    cells.insert(2, f"<td>{getattr(report, 'descripcion', '')}</td>")
