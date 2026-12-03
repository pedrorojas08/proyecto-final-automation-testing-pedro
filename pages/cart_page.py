"""Página del carrito de compras."""

import logging

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from utils import config

logger = logging.getLogger(__name__)


class CartPage:
    _CART_ITEMS = (By.CLASS_NAME, "cart_item")
    _ITEM_NAMES = (By.CLASS_NAME, "inventory_item_name")
    _ITEM_PRICES = (By.CLASS_NAME, "inventory_item_price")
    _CHECKOUT_BUTTON = (By.ID, "checkout")

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, config.ESPERA_EXPLICITA)
        # Verifica que estamos en la página del carrito
        self.wait.until(EC.url_contains("/cart.html"))
        # La URL cambia antes de que la página termine de dibujarse: espero el botón Checkout
        self.wait.until(EC.visibility_of_element_located(self._CHECKOUT_BUTTON))

    def obtener_nombres_productos(self):
        """Devuelve los nombres de los productos del carrito."""
        return [elemento.text for elemento in self.driver.find_elements(*self._ITEM_NAMES)]

    def obtener_precios_productos(self):
        """Devuelve los precios (con $) de los productos del carrito."""
        return [elemento.text for elemento in self.driver.find_elements(*self._ITEM_PRICES)]

    def contar_productos(self):
        """Devuelve la cantidad de productos en el carrito."""
        return len(self.driver.find_elements(*self._CART_ITEMS))

    def quitar_producto(self, nombre):
        """Quita del carrito el producto indicado."""
        for item in self.driver.find_elements(*self._CART_ITEMS):
            if item.find_element(*self._ITEM_NAMES).text == nombre:
                item.find_element(By.TAG_NAME, "button").click()
                logger.info("Producto quitado del carrito: %s", nombre)
                return self
        raise ValueError(f"El producto {nombre} no está en el carrito")

    def proceder_checkout(self):
        """Hace clic en Checkout y devuelve la página del formulario."""
        self.wait.until(EC.element_to_be_clickable(self._CHECKOUT_BUTTON)).click()
        from pages.checkout_page import CheckoutPage
        return CheckoutPage(self.driver)
