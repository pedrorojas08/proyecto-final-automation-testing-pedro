"""Funciones para leer los datos de prueba de la carpeta datos/ (CSV y JSON)."""

import csv
import json

from utils import config


def leer_csv_login(nombre_archivo):
    """Lee el CSV de login y devuelve una lista de tuplas para usar con parametrize.

    Cada tupla es: (usuario, clave, debe_funcionar, mensaje_esperado, descripcion)
    """
    datos = []
    with open(config.CARPETA_DATOS / nombre_archivo, newline="", encoding="utf-8") as archivo:
        lector = csv.DictReader(archivo)
        for fila in lector:
            # En el CSV viene como texto: lo paso a booleano
            debe_funcionar = fila["debe_funcionar"].lower() == "true"
            datos.append((fila["usuario"], fila["clave"], debe_funcionar,
                          fila["mensaje_esperado"], fila["descripcion"]))
    return datos


def leer_csv(nombre_archivo):
    """Lee un CSV y devuelve una lista de diccionarios (una fila = un caso)."""
    with open(config.CARPETA_DATOS / nombre_archivo, newline="", encoding="utf-8") as archivo:
        return list(csv.DictReader(archivo))


def leer_json(nombre_archivo):
    """Lee un archivo JSON y devuelve su contenido."""
    with open(config.CARPETA_DATOS / nombre_archivo, "r", encoding="utf-8") as archivo:
        return json.load(archivo)
