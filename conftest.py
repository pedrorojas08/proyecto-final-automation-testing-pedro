"""Configuración común de Pytest.

- Fixture del navegador (una instancia nueva de Chrome por test).
- Captura de pantalla automática cuando falla una prueba de UI, guardada en
  screenshots/ e incrustada en el reporte HTML.
- Personalización del reporte HTML: título, datos del entorno y columna "Descripción".
- Registro (logging) del inicio y del resultado de cada test.
"""

import base64
import html
import logging
import re
from datetime import datetime

import pytest
from pytest_metadata.plugin import metadata_key

from utils import config as config_proyecto
from utils.driver_factory import crear_driver

logger = logging.getLogger(__name__)


# ---------- Fixtures ----------

@pytest.fixture
def driver():
    """Abre un Chrome nuevo para cada test y lo cierra al terminar."""
    logger.info("Abriendo Chrome (headless=%s)", config_proyecto.HEADLESS)
    navegador = crear_driver()

    yield navegador

    navegador.quit()
    logger.info("Chrome cerrado")


@pytest.fixture(autouse=True)
def registrar_inicio_y_fin(request):
    """Escribe en el log una línea de separación al empezar y al terminar cada test."""
    logger.info("===== INICIO: %s", request.node.nodeid)
    yield
    logger.info("===== FIN: %s", request.node.nodeid)


# ---------- Capturas de pantalla ----------

def _guardar_captura(navegador, nombre_test):
    """Guarda una captura con el nombre del test y la fecha/hora; devuelve la ruta y el PNG en base64."""
    config_proyecto.CARPETA_SCREENSHOTS.mkdir(exist_ok=True)
    # Los tests parametrizados tienen corchetes y espacios: se reemplazan por '_'
    nombre_limpio = re.sub(r"[^\w\-]+", "_", nombre_test).strip("_")
    fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
    archivo = config_proyecto.CARPETA_SCREENSHOTS / f"{nombre_limpio}_{fecha}.png"
    navegador.save_screenshot(str(archivo))
    return archivo, base64.b64encode(archivo.read_bytes()).decode("ascii")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Después de cada fase del test: registra el resultado y, si falló, toma la captura."""
    resultado = yield
    reporte = resultado.get_result()

    # Descripción del test (su docstring) para la columna extra del reporte HTML
    reporte.description = (item.function.__doc__ or "").strip().split("\n")[0]

    if reporte.when == "call":
        logger.info("Resultado de %s: %s (%.2f s)", item.name, reporte.outcome.upper(), reporte.duration)

    # Falla en el test o en su preparación (por ejemplo, el login del fixture)
    if reporte.failed and reporte.when in ("setup", "call"):
        logger.error("Test fallido: %s\n%s", item.nodeid, reporte.longreprtext)
        navegador = item.funcargs.get("driver")
        if navegador is None:
            return  # Prueba de API: no hay navegador que capturar

        try:
            logger.error("URL al momento del fallo: %s", navegador.current_url)
            archivo, imagen_base64 = _guardar_captura(navegador, item.name)
        except Exception as error:  # noqa: BLE001 - la captura nunca debe romper el reporte
            logger.error("No se pudo tomar la captura: %s", error)
            return
        logger.error("Captura guardada en %s", archivo)

        # Se incrusta la imagen en el reporte HTML (queda dentro del archivo, sin depender de rutas)
        pytest_html = item.config.pluginmanager.getplugin("html")
        if pytest_html is not None:
            extras = getattr(reporte, "extras", [])
            extras.append(pytest_html.extras.image(imagen_base64, f"Captura: {archivo.name}"))
            reporte.extras = extras


# ---------- Personalización del reporte HTML ----------

def pytest_configure(config):
    """Ajusta el logging y agrega al reporte los datos del entorno de prueba."""
    # Las librerías externas registran cada comando en DEBUG: se dejan solo sus avisos
    # para que el log muestre los pasos del proyecto y no se llene de ruido.
    for libreria in ("selenium", "urllib3", "faker"):
        logging.getLogger(libreria).setLevel(logging.WARNING)

    metadatos = config.stash.get(metadata_key, None)
    if metadatos is not None:
        metadatos["Sitio UI"] = config_proyecto.BASE_URL
        metadatos["API"] = config_proyecto.API_BASE_URL
        metadatos["Navegador"] = "Chrome (headless)" if config_proyecto.HEADLESS else "Chrome"


def pytest_html_report_title(report):
    report.title = "Reporte de pruebas automatizadas - SauceDemo y JSONPlaceholder"


def pytest_html_results_table_header(cells):
    cells.insert(2, "<th>Descripción</th>")


def pytest_html_results_table_row(report, cells):
    cells.insert(2, f"<td>{html.escape(getattr(report, 'description', ''))}</td>")

