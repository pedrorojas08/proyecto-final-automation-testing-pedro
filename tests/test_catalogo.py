"""Casos de prueba del catálogo de productos."""

import logging

import pytest

from pages.inventory_page import InventoryPage

logger = logging.getLogger(__name__)


@pytest.mark.ui
@pytest.mark.smoke
def test_catalogo_inventario(usuario_logueado):
    """El inventario muestra el título, los productos y los elementos de la interfaz."""
    inventario = usuario_logueado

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


@pytest.mark.ui
@pytest.mark.parametrize("opcion, de_mayor_a_menor", [
    (InventoryPage.ORDEN_PRECIO_MENOR, False),
    (InventoryPage.ORDEN_PRECIO_MAYOR, True),
])
def test_ordenar_por_precio(usuario_logueado, opcion, de_mayor_a_menor):
    """Al ordenar por precio, los precios quedan ordenados."""
    precios = usuario_logueado.ordenar_por(opcion).obtener_precios()
    logger.info("Precios: %s", precios)
    assert precios == sorted(precios, reverse=de_mayor_a_menor), f"Precios mal ordenados: {precios}"


@pytest.mark.ui
@pytest.mark.parametrize("opcion, de_z_a_a", [
    (InventoryPage.ORDEN_NOMBRE_AZ, False),
    (InventoryPage.ORDEN_NOMBRE_ZA, True),
])
def test_ordenar_por_nombre(usuario_logueado, opcion, de_z_a_a):
    """Al ordenar por nombre, los productos quedan en orden alfabético."""
    nombres = usuario_logueado.ordenar_por(opcion).obtener_nombres()
    logger.info("Nombres: %s", nombres)
    assert nombres == sorted(nombres, reverse=de_z_a_a), f"Nombres mal ordenados: {nombres}"
