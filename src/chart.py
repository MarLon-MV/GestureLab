import matplotlib.pyplot as plt
import pandas as pd

from registro import RUTA_CSV


def main(ruta=RUTA_CSV):
    # El CSV no existe hasta que main.py registra el primer gesto
    try:
        datos = pd.read_csv(ruta, encoding="utf-8")
    except FileNotFoundError:
        print("Todavía no hay registro. Ejecuta antes: python src/main.py")
        return

    # Cuenta cuántas veces aparece cada gesto en la columna "gesto"
    conteo = datos["gesto"].value_counts()

    conteo.plot(kind="bar")
    plt.title("Veces que se usó cada gesto")
    plt.xlabel("Gesto")
    plt.ylabel("Veces")
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
