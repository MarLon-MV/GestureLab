import csv
import os
from datetime import datetime

# datos/registro.csv en la raíz del proyecto, se ejecute desde donde se ejecute
RUTA_CSV = os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "datos", "registro.csv")


def registrar(ruta, gesto, postura):
    # Git no guarda carpetas vacías: la creamos si no existe
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    # Hay que mirarlo antes de abrir, porque abrir ya crea el archivo
    archivo_existe = os.path.exists(ruta)
    # "a" añade al final; newline="" evita líneas en blanco en el CSV
    with open(ruta, "a", newline="", encoding="utf-8") as archivo:
        escritor = csv.writer(archivo)
        # La cabecera solo se escribe la primera vez
        if not archivo_existe:
            escritor.writerow(["hora", "gesto", "pulgar",
                               "indice", "corazon", "anular", "menique"])
        hora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        # *postura.values() reparte los 5 ángulos en 5 columnas
        escritor.writerow([hora, gesto, *postura.values()])
