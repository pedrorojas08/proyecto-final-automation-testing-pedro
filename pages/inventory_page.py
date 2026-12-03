"""Page Object de la página de inventario (catálogo de productos)."""

import logging

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from pages.base_page import BasePage
from pages.cart_page import CartPage

logger = logging.getLogger(__name__)


class InventoryPage(BasePage):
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

    # Opciones del selector de orden (atributo value del <select>)
    ORDEN_NOMBRE_AZ = "az"
    ORDEN_NOMBRE_ZA = "za"
    ORDEN_PRECIO_MENOR_MAYOR = "lohi"
    ORDEN_PRECIO_MAYOR_MENOR = "hilo"

    @staticmethod
    def _producto_por_nombre(nombre):
        """Localizador XPath de la tarjeta del producto que tiene ese nombre."""
        return (
            By.XPATH,
            f"//div[@class='inventory_item']"
            f"[.//div[contains(@class, 'inventory_item_name')][normalize-space()='{nombre}']]",
        )

    def esperar_carga(self):
        """Espera explícita hasta que la URL sea la del inventario y se vean los productos."""
        self.esperar_url("/inventory.html")
        self.esperar_visible(self._PRODUCTS)
        return self

    def obtener_titulo(self):
        """Devuelve el título de la sección (debería ser 'Products')."""
        return self.esperar_visible(self._TITLE).text

    def contar_productos(self):
        """Devuelve la cantidad de productos visibles en el catálogo."""
        self.esperar_visible(self._PRODUCTS)
        productos = self.driver.find_elements(*self._PRODUCTS)
        return len([producto for producto in productos if producto.is_displayed()])

    def obtener_nombres_productos(self):
        """Devuelve los nombres de todos los productos, en el orden en que se ven."""
        return self.obtener_textos(self._PRODUCT_NAME)

    def obtener_precios_productos(self):
        """Devuelve los precios de todos los productos como números (sin el '$')."""
        return [float(texto.replace("$", "")) for texto in self.obtener_textos(self._PRODUCT_PRICE)]

    def obtener_nombre_primer_producto(self):
        """Devuelve el nombre del primer producto del catálogo."""
        return self.obtener_nombres_productos()[0]

    def obtener_precio_primer_producto(self):
        """Devuelve el precio del primer producto del catálogo, como texto."""
        return self.obtener_textos(self._PRODUCT_PRICE)[0]

    def obtener_precio_producto(self, nombre):
        """Devuelve el precio (texto, con '$') del producto con ese nombre."""
        tarjeta = self.esperar_visible(self._producto_por_nombre(nombre))
        return tarjeta.find_element(*self._PRODUCT_PRICE).text

    def esta_menu_visible(self):
        """Indica si el botón del menú hamburguesa está visible."""
        return self.esta_visible(self._MENU_BUTTON)

    def esta_filtro_visible(self):
        """Indica si el selector de orden de productos está visible."""
        return self.esta_visible(self._SORT_FILTER)

    def esta_carrito_visible(self):
        """Indica si el ícono del carrito está visible."""
        return self.esta_visible(self._CART_LINK)

    def agregar_primer_producto(self):
        """Agrega el primer producto al carrito y devuelve su nombre."""
        nombre = self.obtener_nombre_primer_producto()
        self.driver.find_elements(*self._ADD_BUTTONS)[0].click()
        logger.info("Producto agregado al carrito: %s", nombre)
        return nombre

    def agregar_producto(self, nombre):
        """Agrega al carrito el producto con el nombre indicado."""
        tarjeta = self.esperar_visible(self._producto_por_nombre(nombre))
        tarjeta.find_element(By.TAG_NAME, "button").click()
        logger.info("Producto agregado al carrito: %s", nombre)
        return self

    def obtener_contador_carrito(self):
        """Espera el badge del carrito y devuelve el número que muestra."""
        return int(self.esperar_visible(self._CART_BADGE).text)

    def esta_contador_carrito_visible(self):
        """Indica si el badge con la cantidad de productos está visible."""
        return self.esta_visible(self._CART_BADGE)

    def ordenar_por(self, opcion):
        """Elige una opción del selector de orden (usar las constantes ORDEN_*)."""
        Select(self.esperar_visible(self._SORT_FILTER)).select_by_value(opcion)
        logger.info("Productos ordenados con la opción '%s'", opcion)
        return self

    def ir_al_carrito(self):
        """Navega al carrito de compras."""
        self.hacer_clic(self._CART_LINK)
        return CartPage(self.driver)

    def cerrar_sesion(self):
        """Abre el menú lateral y hace clic en Logout."""
        self.hacer_clic(self._MENU_BUTTON)
        # El menú se abre con una animación: se espera a que el enlace sea clickeable
        self.hacer_clic(self._LOGOUT_LINK)
        logger.info("Sesión cerrada")
        return self
