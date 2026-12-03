"""Página de inventario (catálogo de productos)."""

import logging

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

from utils import config

logger = logging.getLogger(__name__)


class InventoryPage:
    _TITLE = (By.CSS_SELECTOR, ".header_secondary_container .title")
    _PRODUCTS = (By.CLASS_NAME, "inventory_item")
    _PRODUCT_NAME = (By.CLASS_NAME, "inventory_item_name")
    _PRODUCT_PRICE = (By.CLASS_NAME, "inventory_item_price")
    _ADD_BUTTONS = (By.CSS_SELECTOR, "button[data-test^='add-to-cart']")
    _MENU_BUTTON = (By.ID, "react-burger-menu-btn")
    _LOGOUT_LINK = (By.ID, "logout_sidebar_link")
    _SORT_FILTER = (By.CLASS_NAME, "product_sort_container")
    _CART_LINK = (By.CLASS_NAME, "shopping_cart_link")
    _CART_BADGE = (By.CLASS_NAME, "shopping_cart_badge")

    # Valores del selector de orden
    ORDEN_NOMBRE_AZ = "az"
    ORDEN_NOMBRE_ZA = "za"
    ORDEN_PRECIO_MENOR = "lohi"
    ORDEN_PRECIO_MAYOR = "hilo"

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, config.ESPERA_EXPLICITA)

    def esperar_carga(self):
        """Espera a que cargue el inventario y se vean los productos."""
        self.wait.until(EC.url_contains("/inventory.html"))
        self.wait.until(EC.visibility_of_element_located(self._PRODUCTS))
        return self

    def obtener_titulo(self):
        """Devuelve el título de la sección (debería ser 'Products')."""
        return self.wait.until(EC.visibility_of_element_located(self._TITLE)).text

    def contar_productos(self):
        """Devuelve la cantidad de productos visibles en el catálogo."""
        productos = self.driver.find_elements(*self._PRODUCTS)
        return len([producto for producto in productos if producto.is_displayed()])

    def obtener_nombres(self):
        """Devuelve los nombres de los productos en el orden en que aparecen."""
        return [elemento.text for elemento in self.driver.find_elements(*self._PRODUCT_NAME)]

    def obtener_precios(self):
        """Devuelve los precios como números, sin el signo $."""
        elementos = self.driver.find_elements(*self._PRODUCT_PRICE)
        return [float(elemento.text.replace("$", "")) for elemento in elementos]

    def obtener_nombre_primer_producto(self):
        """Devuelve el nombre del primer producto del catálogo."""
        return self.driver.find_elements(*self._PRODUCT_NAME)[0].text

    def obtener_precio_primer_producto(self):
        """Devuelve el precio del primer producto del catálogo."""
        return self.driver.find_elements(*self._PRODUCT_PRICE)[0].text

    def _buscar_producto(self, nombre):
        """Devuelve la tarjeta del producto que tiene ese nombre."""
        for producto in self.driver.find_elements(*self._PRODUCTS):
            if producto.find_element(*self._PRODUCT_NAME).text == nombre:
                return producto
        raise ValueError(f"No se encontró el producto: {nombre}")

    def obtener_precio_producto(self, nombre):
        """Devuelve el precio (con $) del producto indicado."""
        return self._buscar_producto(nombre).find_element(*self._PRODUCT_PRICE).text

    def esta_menu_visible(self):
        """Indica si el botón del menú hamburguesa está visible."""
        return self.driver.find_element(*self._MENU_BUTTON).is_displayed()

    def esta_filtro_visible(self):
        """Indica si el selector de orden está visible."""
        return self.driver.find_element(*self._SORT_FILTER).is_displayed()

    def esta_carrito_visible(self):
        """Indica si el ícono del carrito está visible."""
        return self.driver.find_element(*self._CART_LINK).is_displayed()

    def agregar_primer_producto(self):
        """Agrega el primer producto al carrito y devuelve su nombre."""
        nombre = self.obtener_nombre_primer_producto()
        self.driver.find_elements(*self._ADD_BUTTONS)[0].click()
        logger.info("Producto agregado al carrito: %s", nombre)
        return nombre

    def agregar_producto(self, nombre):
        """Agrega al carrito el producto indicado."""
        self._buscar_producto(nombre).find_element(By.TAG_NAME, "button").click()
        logger.info("Producto agregado al carrito: %s", nombre)
        return self

    def obtener_contador_carrito(self):
        """Devuelve el número del carrito, o 0 si no hay productos."""
        badges = self.driver.find_elements(*self._CART_BADGE)
        return int(badges[0].text) if badges else 0

    def ordenar_por(self, opcion):
        """Elige una opción del selector de orden (usar las constantes ORDEN_...)."""
        Select(self.driver.find_element(*self._SORT_FILTER)).select_by_value(opcion)
        logger.info("Productos ordenados por '%s'", opcion)
        return self

    def ir_al_carrito(self):
        """Navega al carrito de compras."""
        self.driver.find_element(*self._CART_LINK).click()
        # Importación local para evitar dependencias circulares
        from pages.cart_page import CartPage
        return CartPage(self.driver)

    def hacer_logout(self):
        """Abre el menú lateral y cierra la sesión."""
        self.driver.find_element(*self._MENU_BUTTON).click()
        # El menú se abre con una animación: espero a que se pueda hacer clic
        self.wait.until(EC.element_to_be_clickable(self._LOGOUT_LINK)).click()
        logger.info("Sesión cerrada")
        from pages.login_page import LoginPage
        return LoginPage(self.driver)
