"""Page Object del carrito de compras."""

import logging

from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from pages.checkout_page import CheckoutPage

logger = logging.getLogger(__name__)


class CartPage(BasePage):
    _CART_ITEMS = (By.CLASS_NAME, "cart_item")
    _ITEM_NAMES = (By.CLASS_NAME, "inventory_item_name")
    _ITEM_PRICES = (By.CLASS_NAME, "inventory_item_price")
    _CHECKOUT_BUTTON = (By.ID, "checkout")
    _CONTINUE_SHOPPING_BUTTON = (By.ID, "continue-shopping")

    def __init__(self, driver):
        super().__init__(driver)
        # Verifica que estamos en la página del carrito
        self.esperar_url("/cart.html")

    @staticmethod
    def _boton_quitar(nombre):
        """Localizador del botón Remove del producto con ese nombre."""
        return (
            By.XPATH,
            f"//div[@class='cart_item'][.//div[normalize-space()='{nombre}']]//button",
        )

    def obtener_nombres_productos(self):
        """Devuelve los nombres de los productos del carrito."""
        return self.obtener_textos(self._ITEM_NAMES)

    def obtener_precios_productos(self):
        """Devuelve los precios (texto, con '$') de los productos del carrito."""
        return self.obtener_textos(self._ITEM_PRICES)

    def contar_productos(self):
        """Devuelve la cantidad de productos en el carrito."""
        return len(self.driver.find_elements(*self._CART_ITEMS))

    def quitar_producto(self, nombre):
        """Quita del carrito el producto indicado y espera a que desaparezca."""
        self.hacer_clic(self._boton_quitar(nombre))
        self.wait.until(lambda driver: nombre not in self.obtener_nombres_productos())
        logger.info("Producto quitado del carrito: %s", nombre)
        return self

    def iniciar_checkout(self):
        """Hace clic en Checkout y devuelve la página del formulario de compra."""
        self.hacer_clic(self._CHECKOUT_BUTTON)
        return CheckoutPage(self.driver)
