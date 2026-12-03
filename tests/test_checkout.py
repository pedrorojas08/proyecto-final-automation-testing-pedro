"""Casos de prueba de la compra (checkout).

El comprador se genera con Faker y los formularios incompletos se leen de datos/checkout.csv.
"""

import logging

import pytest
from faker import Faker

from utils.datos import leer_csv, leer_json

logger = logging.getLogger(__name__)

fake = Faker("es_AR")
PRODUCTOS = leer_json("productos.json")
CASOS_INCOMPLETOS = leer_csv("checkout.csv")


@pytest.mark.ui
@pytest.mark.smoke
def test_checkout_completo(usuario_logueado):
    """Se agregan productos y se completa la compra hasta la confirmación."""
    inventario = usuario_logueado
    nombres = [producto["nombre"] for producto in PRODUCTOS]
    for nombre in nombres:
        inventario.agregar_producto(nombre)

    carrito = inventario.ir_al_carrito()
    assert carrito.obtener_nombres_productos() == nombres, "El carrito no tiene los productos elegidos"

    # Datos del comprador distintos en cada ejecución
    checkout = carrito.proceder_checkout()
    checkout.completar_datos(fake.first_name(), fake.last_name(), fake.postcode()).esperar_resumen()

    # El resumen tiene que mostrar los mismos productos y el subtotal correcto
    assert checkout.obtener_nombres_productos() == nombres, "El resumen no muestra los productos elegidos"
    subtotal_esperado = round(sum(float(p["precio"].replace("$", "")) for p in PRODUCTOS), 2)
    assert checkout.obtener_subtotal() == subtotal_esperado, f"El subtotal debería ser {subtotal_esperado}"

    checkout.finalizar_compra()
    mensaje = checkout.obtener_mensaje_confirmacion()
    assert mensaje == "Thank you for your order!", f"Confirmación inesperada: {mensaje}"
    logger.info("Compra completada: %s", mensaje)


@pytest.mark.ui
@pytest.mark.negativo
@pytest.mark.parametrize("caso", CASOS_INCOMPLETOS, ids=[c["descripcion"] for c in CASOS_INCOMPLETOS])
def test_checkout_datos_incompletos(usuario_logueado, caso):
    """Si falta un dato del comprador se muestra un error y no se avanza."""
    inventario = usuario_logueado
    inventario.agregar_primer_producto()
    checkout = inventario.ir_al_carrito().proceder_checkout()

    checkout.completar_datos(caso["nombre"], caso["apellido"], caso["codigo_postal"])

    mensaje = checkout.obtener_mensaje_error()
    assert mensaje == caso["mensaje_esperado"], f"Se esperaba '{caso['mensaje_esperado']}' y apareció '{mensaje}'"
    assert "/checkout-step-one.html" in inventario.driver.current_url, "Avanzó con datos incompletos"
