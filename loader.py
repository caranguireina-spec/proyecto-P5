import json


def cargar_escenario(ruta):
    """Carga un escenario desde un archivo JSON sin datos fijos en el código."""
    with open(ruta, encoding="utf-8") as archivo:
        datos = json.load(archivo)

    datos.setdefault("quantum", 2)
    datos.setdefault("costo_cambio_contexto", 0.0)
    datos.setdefault("apropiativo", True)
    datos.setdefault("aging", {"activo": False, "cada": 5, "sube": 1})
    datos["aging"].setdefault("activo", False)
    datos["aging"].setdefault("cada", 5)
    datos["aging"].setdefault("sube", 1)
    return datos