"""Clase base de todas las páginas: agrupa las esperas y acciones comunes."""

import logging

from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from utils import config

logger = logging.getLogger(__name__)


class BasePage:
    """Acciones genéricas que comparten todos los Page Objects."""

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, config.ESPERA_EXPLICITA)

    def esperar_visible(self, localizador):
        """Espera a que el elemento sea visible y lo devuelve."""
        return self.wait.until(EC.visibility_of_element_located(localizador))

    def esperar_clickeable(self, localizador):
        """Espera a que el elemento se pueda clickear y lo devuelve."""
        return self.wait.until(EC.element_to_be_clickable(localizador))

    def esperar_url(self, fragmento):
        """Espera a que la URL actual contenga el fragmento indicado."""
        self.wait.until(EC.url_contains(fragmento))
        logger.debug("URL actual: %s", self.driver.current_url)

    def hacer_clic(self, localizador):
        """Espera a que el elemento sea clickeable y hace clic en él."""
        logger.debug("Clic en %s", localizador)
        self.esperar_clickeable(localizador).click()

    def escribir(self, localizador, texto):
        """Limpia el campo y escribe el texto indicado."""
        campo = self.esperar_visible(localizador)
        campo.clear()
        campo.send_keys(texto)

    def obtener_textos(self, localizador):
        """Devuelve el texto de todos los elementos que coinciden con el localizador."""
        return [elemento.text for elemento in self.driver.find_elements(*localizador)]

    def esta_visible(self, localizador):
        """Indica si existe al menos un elemento visible con ese localizador."""
        elementos = self.driver.find_elements(*localizador)
        return any(elemento.is_displayed() for elemento in elementos)
