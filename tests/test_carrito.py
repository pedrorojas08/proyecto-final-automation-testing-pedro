"""Casos de prueba del carrito de compras.

Los productos y sus precios se leen de datos/productos.json.
"""

import logging

import pytest

from utils.datos import leer_json

logger = logging.getLogger(__name__)

PRODUCTOS = leer_json("productos.json")


@pytest.mark.ui
@pytest.mark.smoke
@pytest.mark.parametrize("producto", PRODUCTOS, ids=[p["nombre"] for p in PRODUCTOS])
def test_agregar_producto_al_carrito(usuario_logueado, producto):
    """Al agregar un producto, el contador sube a 1 y el producto aparece en el carrito."""
    inventario = usuario_logueado
    assert inventario.obtener_precio_producto(producto["nombre"]) == producto["precio"], (
        f"El precio de {producto['nombre']} no es {producto['precio']}"
    )

    inventario.agregar_producto(producto["nombre"])
    assert inventario.obtener_contador_carrito() == 1, "El contador del carrito debería mostrar 1"

    carrito = inventario.ir_al_carrito()
    assert carrito.obtener_nombres_productos() == [producto["nombre"]], "El producto no está en el carrito"
    assert carrito.obtener_precios_productos() == [producto["precio"]], "Precio incorrecto en el carrito"
    logger.info("Producto verificado en el carrito: %s", producto["nombre"])


@pytest.mark.ui
def test_quitar_producto_del_carrito(usuario_logueado):
    """Al quitar un producto del carrito quedan los demás y el contador baja."""
    inventario = usuario_logueado
    nombres = [producto["nombre"] for producto in PRODUCTOS]
    for nombre in nombres:
        inventario.agregar_producto(nombre)
    assert inventario.obtener_contador_carrito() == len(nombres), "No se agregaron todos los productos"

    carrito = inventario.ir_al_carrito()
    carrito.quitar_producto(nombres[0])

    assert carrito.obtener_nombres_productos() == nombres[1:], "Quedaron productos incorrectos en el carrito"
    assert inventario.obtener_contador_carrito() == len(nombres) - 1, "El contador no bajó"
