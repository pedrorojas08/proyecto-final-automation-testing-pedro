"""Página del checkout: datos del comprador, resumen y confirmación."""

import logging

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from utils import config

logger = logging.getLogger(__name__)


class CheckoutPage:
    # Formulario con los datos del comprador
    _FIRST_NAME = (By.ID, "first-name")
    _LAST_NAME = (By.ID, "last-name")
    _POSTAL_CODE = (By.ID, "postal-code")
    _CONTINUE_BUTTON = (By.ID, "continue")
    _ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")
    # Resumen y confirmación
    _ITEM_NAMES = (By.CLASS_NAME, "inventory_item_name")
    _SUBTOTAL = (By.CLASS_NAME, "summary_subtotal_label")
    _FINISH_BUTTON = (By.ID, "finish")
    _COMPLETE_HEADER = (By.CLASS_NAME, "complete-header")

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, config.ESPERA_EXPLICITA)
        # Verifica que estamos en el formulario del checkout
        self.wait.until(EC.url_contains("/checkout-step-one.html"))

    def completar_datos(self, nombre, apellido, codigo_postal):
        """Completa los datos del comprador y hace clic en Continue."""
        self.wait.until(EC.visibility_of_element_located(self._FIRST_NAME)).send_keys(nombre)
        self.driver.find_element(*self._LAST_NAME).send_keys(apellido)
        self.driver.find_element(*self._POSTAL_CODE).send_keys(codigo_postal)
        self.driver.find_element(*self._CONTINUE_BUTTON).click()
        logger.info("Datos del comprador: %s %s (%s)", nombre, apellido, codigo_postal)
        return self

    def esperar_resumen(self):
        """Espera la página con el resumen de la compra."""
        self.wait.until(EC.url_contains("/checkout-step-two.html"))
        return self

    def obtener_mensaje_error(self):
        """Devuelve el mensaje de error del formulario."""
        return self.wait.until(EC.visibility_of_element_located(self._ERROR_MESSAGE)).text

    def obtener_nombres_productos(self):
        """Devuelve los nombres de los productos del resumen."""
        return [elemento.text for elemento in self.driver.find_elements(*self._ITEM_NAMES)]

    def obtener_subtotal(self):
        """Devuelve el subtotal como número. Ejemplo: 'Item total: $29.99' -> 29.99"""
        texto = self.driver.find_element(*self._SUBTOTAL).text
        return float(texto.split("$")[1])

    def finalizar_compra(self):
        """Hace clic en Finish y espera la página de confirmación."""
        self.driver.find_element(*self._FINISH_BUTTON).click()
        self.wait.until(EC.url_contains("/checkout-complete.html"))
        logger.info("Compra finalizada")
        return self

    def obtener_mensaje_confirmacion(self):
        """Devuelve el encabezado de la página de compra completada."""
        return self.wait.until(EC.visibility_of_element_located(self._COMPLETE_HEADER)).text
