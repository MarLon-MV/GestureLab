import json
import os

# Carpeta donde está este archivo (src)
CARPETA_SRC = os.path.dirname(os.path.abspath(__file__))
# La carpeta de arriba es la raíz del proyecto
CARPETA_PROYECTO = os.path.dirname(CARPETA_SRC)
# Ruta completa de config.json, se ejecute desde donde se ejecute
RUTA_CONFIG = os.path.join(CARPETA_PROYECTO, "config.json")


def cargar_configuracion(ruta):
    # utf-8 para que se lea bien la ñ de "puño"
    with open(ruta, "r", encoding="utf-8") as archivo:
        # json.load convierte el contenido en un diccionario
        config = json.load(archivo)
    return config


if __name__ == "__main__":
    config = cargar_configuracion(RUTA_CONFIG)
    print(config["servos"]["indice"])
    print(config["gestos"]["puño"])
