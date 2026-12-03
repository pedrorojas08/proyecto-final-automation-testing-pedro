"""Datos de prueba aleatorios generados con Faker."""

from faker import Faker

# Datos con formato argentino (nombres, apellidos y códigos postales)
fake = Faker("es_AR")


def generar_comprador():
    """Devuelve un comprador ficticio distinto en cada ejecución."""
    return {
        "nombre": fake.first_name(),
        "apellido": fake.last_name(),
        "codigo_postal": fake.postcode(),
    }
