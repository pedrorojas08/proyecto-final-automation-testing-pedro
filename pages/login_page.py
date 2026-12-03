"""Page Object de la pantalla de login de SauceDemo."""

import logging

from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from utils import config

logger = logging.getLogger(__name__)


class LoginPage(BasePage):
    URL = config.BASE_URL

    # Localizadores (prioridad: ID -> Name -> CSS corto -> XPath)
    _USER_INPUT = (By.ID, "user-name")
    _PASS_INPUT = (By.NAME, "password")
    _LOGIN_BUTTON = (By.CSS_SELECTOR, "input[type='submit']")
    _ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")

    def abrir(self):
        """Carga la URL de login en el navegador."""
        logger.info("Abriendo %s", self.URL)
        self.driver.get(self.URL)
        return self

    def completar_usuario(self, usuario):
        """Escribe el nombre de usuario."""
        self.escribir(self._USER_INPUT, usuario)
        return self

    def completar_clave(self, clave):
        """Escribe la contraseña."""
        self.escribir(self._PASS_INPUT, clave)
        return self

    def hacer_clic_login(self):
        """Hace clic en el botón Login."""
        self.hacer_clic(self._LOGIN_BUTTON)
        return self

    def login_completo(self, usuario=config.USUARIO_VALIDO, clave=config.CLAVE_VALIDA):
        """Completa usuario y contraseña y envía el formulario."""
        self.completar_usuario(usuario)
        self.completar_clave(clave)
        self.hacer_clic_login()
        logger.info("Login enviado con el usuario '%s'", usuario)
        return self

    def obtener_mensaje_error(self):
        """Devuelve el texto del mensaje de error de login."""
        mensaje = self.esperar_visible(self._ERROR_MESSAGE).text
        logger.info("Mensaje de error mostrado: %s", mensaje)
        return mensaje

    def esta_formulario_visible(self):
        """Indica si el botón de login está visible (estamos en la pantalla de login)."""
        return self.esta_visible(self._LOGIN_BUTTON)
