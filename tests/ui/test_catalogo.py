"""Casos de prueba del catálogo de productos: contenido de la página y ordenamiento."""

import logging

import pytest

from pages.inventory_page import InventoryPage

logger = logging.getLogger(__name__)

pytestmark = pytest.mark.ui


@pytest.mark.smoke
def test_catalogo_inventario(inventario):
    """El inventario muestra el título, los productos y los elementos de la interfaz."""
    assert inventario.obtener_titulo() == "Products", "Título de sección incorrecto"

    # Debe haber al menos un producto visible
    cantidad = inventario.contar_productos()
    assert cantidad > 0, "No se encontraron productos visibles en el inventario"

    # Nombre y precio del primer producto
    nombre = inventario.obtener_nombre_primer_producto()
    precio = inventario.obtener_precio_primer_producto()
    assert nombre != "", "El primer producto no tiene nombre"
    assert precio.startswith("$"), f"Precio con formato inesperado: {precio}"
    logger.info("Productos: %d. Primero: %s (%s)", cantidad, nombre, precio)

    # Elementos importantes de la interfaz
    assert inventario.esta_menu_visible(), "Falta el botón del menú"
    assert inventario.esta_filtro_visible(), "Falta el filtro de orden"
    assert inventario.esta_carrito_visible(), "Falta el ícono del carrito"


@pytest.mark.parametrize(
    "opcion, descendente",
    [
        pytest.param(InventoryPage.ORDEN_PRECIO_MENOR_MAYOR, False, id="precio_menor_a_mayor"),
        pytest.param(InventoryPage.ORDEN_PRECIO_MAYOR_MENOR, True, id="precio_mayor_a_menor"),
    ],
)
def test_ordenar_por_precio(inventario, opcion, descendente):
    """Al ordenar por precio, la lista de precios queda ordenada en ese sentido."""
    inventario.ordenar_por(opcion)

    precios = inventario.obtener_precios_productos()
    logger.info("Precios después de ordenar: %s", precios)
    assert precios == sorted(precios, reverse=descendente), f"Precios mal ordenados: {precios}"


@pytest.mark.parametrize(
    "opcion, descendente",
    [
        pytest.param(InventoryPage.ORDEN_NOMBRE_AZ, False, id="nombre_a_z"),
        pytest.param(InventoryPage.ORDEN_NOMBRE_ZA, True, id="nombre_z_a"),
    ],
)
def test_ordenar_por_nombre(inventario, opcion, descendente):
    """Al ordenar por nombre, los productos quedan en orden alfabético en ese sentido."""
    inventario.ordenar_por(opcion)

    nombres = inventario.obtener_nombres_productos()
    logger.info("Nombres después de ordenar: %s", nombres)
    assert nombres == sorted(nombres, reverse=descendente), f"Nombres mal ordenados: {nombres}"
