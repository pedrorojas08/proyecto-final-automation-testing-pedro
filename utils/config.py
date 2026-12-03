"""Configuración general del proyecto: URL, credenciales, tiempos y carpetas."""

import os
from pathlib import Path

# Sitio bajo prueba
BASE_URL = "https://www.saucedemo.com/"

# Credenciales válidas de SauceDemo
USUARIO_VALIDO = "standard_user"
CLAVE_VALIDA = "secret_sauce"

# API bajo prueba y tiempo máximo de espera de cada petición, en segundos
API_BASE_URL = "https://jsonplaceholder.typicode.com"
API_TIMEOUT = 15

# Tiempo máximo de las esperas explícitas, en segundos.
# No se usa espera implícita: mezclar ambas hace que los tiempos sean impredecibles.
ESPERA_EXPLICITA = 10

# Ejecutar con HEADLESS=1 para no mostrar la ventana del navegador
HEADLESS = os.getenv("HEADLESS") == "1"

# Carpetas del proyecto
RAIZ_PROYECTO = Path(__file__).parent.parent
CARPETA_DATOS = RAIZ_PROYECTO / "datos"
CARPETA_SCREENSHOTS = RAIZ_PROYECTO / "screenshots"
