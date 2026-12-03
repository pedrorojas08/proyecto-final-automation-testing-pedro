"""Cliente HTTP de la API pública JSONPlaceholder, construido con Requests.

Centraliza la URL base, los encabezados, el tiempo de espera y el registro (logging)
de cada petición, para que las pruebas solo describan qué se pide y qué se espera.
"""

import logging

import requests

from utils import config

logger = logging.getLogger(__name__)


class ApiClient:
    def __init__(self, base_url=config.API_BASE_URL, timeout=config.API_TIMEOUT):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        # Una sesión reutiliza la conexión entre peticiones y comparte los encabezados
        self.session = requests.Session()
        self.session.headers.update(
            {"Content-Type": "application/json; charset=UTF-8", "Accept": "application/json"}
        )

    def _enviar(self, metodo, ruta, **kwargs):
        """Envía la petición, registra el resultado en el log y devuelve la respuesta."""
        url = f"{self.base_url}/{ruta.lstrip('/')}"
        logger.info("%s %s", metodo, url)
        if "json" in kwargs:
            logger.debug("Cuerpo enviado: %s", kwargs["json"])

        respuesta = self.session.request(metodo, url, timeout=self.timeout, **kwargs)

        duracion_ms = respuesta.elapsed.total_seconds() * 1000
        logger.info("Respuesta %s en %.0f ms", respuesta.status_code, duracion_ms)
        logger.debug("Cuerpo recibido: %s", respuesta.text[:500])
        return respuesta

    def get(self, ruta, params=None):
        return self._enviar("GET", ruta, params=params)

    def post(self, ruta, datos):
        return self._enviar("POST", ruta, json=datos)

    def put(self, ruta, datos):
        return self._enviar("PUT", ruta, json=datos)

    def patch(self, ruta, datos):
        return self._enviar("PATCH", ruta, json=datos)

    def delete(self, ruta):
        return self._enviar("DELETE", ruta)

    def cerrar(self):
        """Cierra la sesión HTTP."""
        self.session.close()
