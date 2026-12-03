"""Page Object del proceso de checkout: datos del comprador, resumen y confirmación."""

import logging

from selenium.webdriver.common.by import By

from pages.base_page import BasePage

logger = logging.getLogger(__name__)


class CheckoutPage(BasePage):
    # Paso 1: formulario con los datos del comprador
    _FIRST_NAME = (By.ID, "first-name")
    _LAST_NAME = (By.ID, "last-name")
    _POSTAL_CODE = (By.ID, "postal-code")
    _CONTINUE_BUTTON = (By.ID, "continue")
    _ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")
    # Paso 2: resumen de la compra
    _ITEM_NAMES = (By.CLASS_NAME, "inventory_item_name")
    _SUBTOTAL = (By.CLASS_NAME, "summary_subtotal_label")
    _FINISH_BUTTON = (By.ID, "finish")
    # Confirmación
    _COMPLETE_HEADER = (By.CLASS_NAME, "complete-header")

    def __init__(self, driver):
        super().__init__(driver)
        # Verifica que estamos en el primer paso del checkout
        self.esperar_url("/checkout-step-one.html")

    def completar_datos(self, nombre, apellido, codigo_postal):
        """Escribe los datos del comprador (sin enviar el formulario)."""
        self.escribir(self._FIRST_NAME, nombre)
        self.escribir(self._LAST_NAME, apellido)
        self.escribir(self._POSTAL_CODE, codigo_postal)
        logger.info("Datos del comprador: %s %s (CP %s)", nombre, apellido, codigo_postal)
        return self

    def continuar(self):
        """Hace clic en Continue (sin esperar el resumen: puede haber un error)."""
        self.hacer_clic(self._CONTINUE_BUTTON)
        return self

    def continuar_al_resumen(self):
        """Hace clic en Continue y espera el resumen de la compra."""
        self.continuar()
        self.esperar_url("/checkout-step-two.html")
        return self

    def obtener_mensaje_error(self):
        """Devuelve el mensaje de error del formulario."""
        mensaje = self.esperar_visible(self._ERROR_MESSAGE).text
        logger.info("Error en el formulario de checkout: %s", mensaje)
        return mensaje

    def obtener_nombres_productos(self):
        """Devuelve los nombres de los productos del resumen."""
        return self.obtener_textos(self._ITEM_NAMES)

    def obtener_subtotal(self):
        """Devuelve el subtotal del resumen como número (ej.: 'Item total: $29.99' -> 29.99)."""
        texto = self.esperar_visible(self._SUBTOTAL).text
        return float(texto.split("$")[1])

    def finalizar_compra(self):
        """Hace clic en Finish y espera la página de confirmación."""
        self.hacer_clic(self._FINISH_BUTTON)
        self.esperar_url("/checkout-complete.html")
        logger.info("Compra finalizada")
        return self

    def obtener_mensaje_confirmacion(self):
        """Devuelve el encabezado de la página de compra completada."""
        return self.esperar_visible(self._COMPLETE_HEADER).text
