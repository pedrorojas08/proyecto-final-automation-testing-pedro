"""Casos de prueba del carrito de compras.

Los productos y sus precios esperados se leen de datos/productos.json.
"""

import logging

import pytest

from utils.lector_datos import leer_json, productos

logger = logging.getLogger(__name__)

pytestmark = pytest.mark.ui


@pytest.mark.smoke
@pytest.mark.parametrize("producto", productos())
def test_agregar_producto_al_carrito(driver, inventario, producto):
    """Al agregar un producto, el contador sube a 1 y el producto aparece en el carrito con su precio."""
    assert inventario.obtener_precio_producto(producto["nombre"]) == producto["precio"], (
        f"El precio de '{producto['nombre']}' en el catálogo no es {producto['precio']}"
    )

    inventario.agregar_producto(producto["nombre"])

    # Espera explícita del badge del carrito
    contador = inventario.obtener_contador_carrito()
    assert contador == 1, f"El contador debería mostrar 1, pero muestra {contador}"

    carrito = inventario.ir_al_carrito()
    assert "/cart.html" in driver.current_url, "No se navegó al carrito"
    assert carrito.obtener_nombres_productos() == [producto["nombre"]], (
        f"El carrito debería tener solo '{producto['nombre']}'"
    )
    assert carrito.obtener_precios_productos() == [producto["precio"]], "Precio incorrecto en el carrito"
    logger.info("Producto verificado en el carrito: %s", producto["nombre"])


def test_quitar_producto_del_carrito(inventario):
    """Al quitar un producto del carrito, solo quedan los demás y el contador baja."""
    nombres = [producto["nombre"] for producto in leer_json("productos.json")]
    for nombre in nombres:
        inventario.agregar_producto(nombre)
    assert inventario.obtener_contador_carrito() == len(nombres), "No se agregaron todos los productos"

    carrito = inventario.ir_al_carrito()
    producto_a_quitar = nombres[0]
    carrito.quitar_producto(producto_a_quitar)

    restantes = carrito.obtener_nombres_productos()
    assert producto_a_quitar not in restantes, f"'{producto_a_quitar}' sigue en el carrito"
    assert restantes == nombres[1:], f"Productos restantes inesperados: {restantes}"
    assert inventario.obtener_contador_carrito() == len(nombres) - 1, "El contador no bajó"
