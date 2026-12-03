"""Lectura de los datos de prueba guardados en archivos externos (carpeta datos/)."""

import csv
import json

import pytest

from utils import config


def leer_csv(nombre_archivo):
    """Lee un CSV de la carpeta datos/ y devuelve una lista de diccionarios (una fila = un caso)."""
    ruta = config.CARPETA_DATOS / nombre_archivo
    with open(ruta, encoding="utf-8", newline="") as archivo:
        return list(csv.DictReader(archivo))


def leer_json(nombre_archivo):
    """Lee un JSON de la carpeta datos/ y devuelve su contenido."""
    ruta = config.CARPETA_DATOS / nombre_archivo
    with open(ruta, encoding="utf-8") as archivo:
        return json.load(archivo)


def casos_login(resultado):
    """Casos de login.csv con el resultado indicado ('exito' o 'error'), listos para parametrize.

    Cada caso lleva como id la columna 'caso', para que el reporte muestre un nombre claro,
    por ejemplo: test_login_fallido[usuario_bloqueado].
    """
    return [
        pytest.param(fila, id=fila["caso"])
        for fila in leer_csv("login.csv")
        if fila["resultado"] == resultado
    ]


def casos_csv(nombre_archivo):
    """Todos los casos de un CSV, con la columna 'caso' como id, listos para parametrize."""
    return [pytest.param(fila, id=fila["caso"]) for fila in leer_csv(nombre_archivo)]


def productos():
    """Productos de productos.json, con el nombre del producto como id."""
    return [pytest.param(producto, id=producto["nombre"]) for producto in leer_json("productos.json")]
