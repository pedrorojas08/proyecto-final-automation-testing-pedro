"""Configuración general del proyecto: URLs, credenciales, tiempos y carpetas."""

import os
from pathlib import Path

# Sitio web bajo prueba
BASE_URL = "https://www.saucedemo.com/"

# Credenciales válidas de SauceDemo
USUARIO_VALIDO = "standard_user"
CLAVE_VALIDA = "secret_sauce"

# API bajo prueba
API_BASE_URL = "https://jsonplaceholder.typicode.com"

# Tiempos en segundos
ESPERA_EXPLICITA = 10        # espera máxima de Selenium
TIMEOUT_API = 10             # espera máxima de cada petición
TIEMPO_MAXIMO_RESPUESTA = 3  # una respuesta de la API más lenta que esto se considera falla

# Ejecutar con HEADLESS=1 para no mostrar la ventana del navegador
HEADLESS = os.getenv("HEADLESS") == "1"

# Carpetas del proyecto
RAIZ_PROYECTO = Path(__file__).parent.parent
CARPETA_DATOS = RAIZ_PROYECTO / "datos"
CARPETA_SCREENSHOTS = RAIZ_PROYECTO / "screenshots"
