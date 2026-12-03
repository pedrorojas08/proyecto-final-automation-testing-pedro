"""Validación reutilizable de las respuestas de la API."""

import logging

from utils import config

logger = logging.getLogger(__name__)


def validar_respuesta(respuesta, codigo_esperado, campos_esperados=None,
                      tiempo_maximo=config.TIEMPO_MAXIMO_RESPUESTA):
    """Valida una respuesta en 4 niveles y devuelve el cuerpo ya convertido desde JSON.

    1. Código de estado
    2. Encabezado Content-Type
    3. Campos del JSON (si se pasan campos_esperados). Si la respuesta es una lista,
       se revisa cada elemento.
    4. Tiempo de respuesta
    """
    segundos = respuesta.elapsed.total_seconds()
    logger.info("%s %s -> %s (%.2f s)", respuesta.request.method, respuesta.url,
                respuesta.status_code, segundos)

    # Nivel 1: código de estado
    assert respuesta.status_code == codigo_esperado, (
        f"Se esperaba {codigo_esperado} y llegó {respuesta.status_code}"
    )

    # Nivel 2: encabezados
    assert "application/json" in respuesta.headers.get("Content-Type", ""), "La respuesta no es JSON"

    # Nivel 3: estructura del JSON
    cuerpo = respuesta.json()
    if campos_esperados:
        elementos = cuerpo if isinstance(cuerpo, list) else [cuerpo]
        for elemento in elementos:
            faltantes = campos_esperados - set(elemento.keys())
            assert not faltantes, f"Faltan los campos {faltantes} en {elemento}"

    # Nivel 4: tiempo de respuesta
    assert segundos < tiempo_maximo, f"La API tardó {segundos:.2f} s (máximo {tiempo_maximo} s)"

    return cuerpo
