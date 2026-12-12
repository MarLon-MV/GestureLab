import json
import os

# Carpeta donde está este archivo (src)
CARPETA_SRC = os.path.dirname(os.path.abspath(__file__))
# La carpeta de arriba es la raíz del proyecto
CARPETA_PROYECTO = os.path.dirname(CARPETA_SRC)
# Ruta completa de config.json, se ejecute desde donde se ejecute
RUTA_CONFIG = os.path.join(CARPETA_PROYECTO, "config.json")


def cargar_configuracion(ruta):
    # TODO 1: abre el archivo en modo lectura con encoding="utf-8"
    #         usando "with open(...) as archivo:"
    with open(ruta, "r", encoding="utf-8") as archivo:
        # TODO 2: dentro del with, carga el contenido con json.load(archivo)
        config = json.load(archivo)
    # TODO 3: devuelve el diccionario resultante
    return config


if __name__ == "__main__":
    config = cargar_configuracion(RUTA_CONFIG)
    print(config["servos"]["indice"])
    print(config["gestos"]["puño"])
