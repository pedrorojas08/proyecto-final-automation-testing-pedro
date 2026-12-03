"""Validaciones reutilizables para las respuestas JSON de la API."""

# Estructura esperada de cada recurso: nombre del campo -> tipo de dato
ESTRUCTURA_POST = {"userId": int, "id": int, "title": str, "body": str}
ESTRUCTURA_COMENTARIO = {"postId": int, "id": int, "name": str, "email": str, "body": str}
ESTRUCTURA_USUARIO = {"id": int, "name": str, "username": str, "email": str, "address": dict}


def validar_estructura(objeto, estructura):
    """Verifica que el objeto tenga todos los campos esperados con el tipo correcto.

    Junta todos los problemas en un solo mensaje, para ver de una vez qué falló.
    """
    assert isinstance(objeto, dict), f"Se esperaba un objeto JSON y llegó {type(objeto).__name__}"
    problemas = []
    for campo, tipo in estructura.items():
        if campo not in objeto:
            problemas.append(f"falta el campo '{campo}'")
        elif not isinstance(objeto[campo], tipo):
            problemas.append(
                f"'{campo}' debería ser {tipo.__name__} y es {type(objeto[campo]).__name__}"
            )
    assert not problemas, "Estructura JSON incorrecta: " + "; ".join(problemas)
