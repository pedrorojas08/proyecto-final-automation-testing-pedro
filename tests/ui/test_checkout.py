"""Casos de prueba del proceso de compra (checkout) en SauceDemo.

El comprador del flujo completo se genera con Faker; los casos con datos
incompletos se leen de datos/checkout.csv.
"""

import logging

import pytest

from utils.generador_datos import generar_comprador
from utils.lector_datos import casos_csv, leer_json

logger = logging.getLogger(__name__)

pytestmark = pytest.mark.ui


@pytest.mark.smoke
def test_checkout_completo(inventario):
    """Un usuario agrega productos y completa la compra hasta la confirmación."""
    productos = leer_json("productos.json")
    for producto in productos:
        inventario.agregar_producto(producto["nombre"])

    carrito = inventario.ir_al_carrito()
    nombres_esperados = [producto["nombre"] for producto in productos]
    assert carrito.obtener_nombres_productos() == nombres_esperados, "El carrito no tiene los productos elegidos"

    comprador = generar_comprador()
    checkout = carrito.iniciar_checkout()
    checkout.completar_datos(
        comprador["nombre"], comprador["apellido"], comprador["codigo_postal"]
    ).continuar_al_resumen()

    # El resumen debe mostrar los mismos productos y el subtotal correcto
    assert checkout.obtener_nombres_productos() == nombres_esperados, "El resumen no muestra los productos elegidos"
    subtotal_esperado = round(sum(float(p["precio"].replace("$", "")) for p in productos), 2)
    assert checkout.obtener_subtotal() == subtotal_esperado, (
        f"Subtotal incorrecto: se esperaba {subtotal_esperado}"
    )

    checkout.finalizar_compra()
    mensaje = checkout.obtener_mensaje_confirmacion()
    assert mensaje == "Thank you for your order!", f"Confirmación inesperada: {mensaje}"
    logger.info("Compra completada: %s", mensaje)


@pytest.mark.negativo
@pytest.mark.parametrize("caso", casos_csv("checkout.csv"))
def test_checkout_datos_incompletos(driver, inventario, caso):
    """Si falta un dato del comprador, se muestra un error y no se avanza al resumen."""
    inventario.agregar_primer_producto()
    checkout = inventario.ir_al_carrito().iniciar_checkout()

    checkout.completar_datos(caso["nombre"], caso["apellido"], caso["codigo_postal"]).continuar()

    mensaje = checkout.obtener_mensaje_error()
    assert mensaje == caso["mensaje_esperado"], (
        f"Mensaje inesperado.\nEsperado: {caso['mensaje_esperado']}\nObtenido: {mensaje}"
    )
    assert "/checkout-step-one.html" in driver.current_url, "Avanzó al resumen con datos incompletos"
