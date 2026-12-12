import json
import os

import cv2
import mediapipe as mp
import pybullet as p
import pygame
from mediapipe.tasks.python import BaseOptions
from mediapipe.tasks.python import vision

from gestos import GestoManoAbierta, GestoPuño, GestoPinza
from estabilizador import Estabilizador
from angulos import calcular_angulos_servos, calibrar, PUNTOS_ANGULO
from configuracion import cargar_configuracion, RUTA_CONFIG
from actuadores import crear_servos
from mano_3d import Mano3D
from registro import registrar, RUTA_CSV

# Ruta completa del modelo, se ejecute desde donde se ejecute
CARPETA_PROYECTO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUTA_MODELO = os.path.join(CARPETA_PROYECTO, "modelos", "hand_landmarker.task")


def crear_detector():

    vision_options = vision.HandLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=RUTA_MODELO),
        num_hands=1
    )

    vision_detector = vision.HandLandmarker.create_from_options(vision_options)
    return vision_detector


def dibujar_mano(fotograma, landmarks):
    # shape devuelve (alto, ancho, canales); nos quedamos con los dos primeros
    alto, ancho = fotograma.shape[:2]

    for punto in landmarks:
        x = int(punto.x * ancho)
        y = int(punto.y * alto)

        cv2.circle(fotograma, (x, y), 5, (0, 255, 0), -1)


def main():

    # Primero los archivos: si falta algo, se sale sin llegar a abrir la cámara
    try:
        config = cargar_configuracion(RUTA_CONFIG)
        # Comprueba que están todos los datos de cada dedo
        for dedo in PUNTOS_ANGULO:
            datos = config["servos"][dedo]
            for campo in ["angulo_min", "angulo_max", "recto", "doblado"]:
                if campo not in datos:
                    raise KeyError(campo)
        servos = crear_servos(config)
        detector = crear_detector()
        mano_3d = Mano3D()
    except FileNotFoundError as error:
        print("Falta un archivo:", error)
        return
    except json.JSONDecodeError as error:
        print("config.json está mal escrito:", error)
        return
    except KeyError as error:
        print("Falta un dato en config.json:", error)
        return
    except RuntimeError as error:
        print("No se pudo cargar el modelo:", error)
        return
    except p.error as error:
        print("No se pudo cargar el modelo 3D:", error)
        return

    camara = cv2.VideoCapture(0)

    if not camara.isOpened():
        print("No se pudo abrir la cámara.")
        detector.close()
        return

    # La pinza va primero: con 3 dedos extendidos también cuenta 5 dedos y
    # GestoManoAbierta la taparía
    gestos = [GestoPinza(), GestoPuño(), GestoManoAbierta()]
    estabilizador = Estabilizador()
    # Ventana de pygame y un servo por dedo
    pygame.init()
    pantalla = pygame.display.set_mode((600, 500))
    pygame.display.set_caption("Mano simulada")
    salir = False
    ultimo_gesto = None

    while True:

        ok, fotograma = camara.read()

        if not ok:
            print("No se pudo leer el fotograma.")
            break

        fotograma = cv2.flip(fotograma, 1)

        rgb = cv2.cvtColor(fotograma, cv2.COLOR_BGR2RGB)

        imagen_mp = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

        resultado = detector.detect(imagen_mp)

        # Se reinicia en cada fotograma: si no hay gesto, se queda en None
        gesto_detectado = None

        if resultado.hand_landmarks:
            dibujar_mano(fotograma, resultado.hand_landmarks[0])
            landmarks = resultado.hand_landmarks[0]

            for gesto in gestos:
                if gesto.detectar(landmarks):
                    # Apuntamos el nombre del gesto y dejamos de buscar
                    gesto_detectado = gesto.nombre
                    break

            # Ángulo de cada servo según lo doblado que está cada dedo
            alto, ancho = fotograma.shape[:2]
            angulos = calcular_angulos_servos(landmarks, ancho, alto)

            y = 120
            for dedo, medido in angulos.items():
                servo = config["servos"][dedo]
                angulo = calibrar(medido, servo["recto"], servo["doblado"],
                                  servo["angulo_min"], servo["angulo_max"])
                servos[dedo].ejecutar(angulo)
                cv2.putText(fotograma, f"{dedo}: {int(angulo)}", (10, y),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)
                y += 30

        # Se llama SIEMPRE, también sin mano, para que el historial avance
        gesto_estable = estabilizador.actualizar(gesto_detectado)

        if gesto_estable is not None:
            cv2.putText(fotograma, f"Gesto estable: {gesto_estable}", (10, 80),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

        # Solo es True en el fotograma en que cambia el gesto estable
        gesto_nuevo = gesto_estable != ultimo_gesto
        ultimo_gesto = gesto_estable

        if gesto_estable is not None:
            try:
                # Atajo: con un gesto estable manda la postura fija del config
                postura = config["gestos"][gesto_estable]
                for dedo, angulo in postura.items():
                    servos[dedo].ejecutar(angulo)

                # Se guarda una vez por gesto, no en cada fotograma
                if gesto_nuevo:
                    registrar(RUTA_CSV, gesto_estable, postura)
            except KeyError as error:
                if gesto_nuevo:
                    print("Falta en config.json:", error)
            except ValueError as error:
                if gesto_nuevo:
                    print("Ángulo no válido en config.json:", error)

        cv2.imshow("GestureLab", fotograma)

        # La X de la ventana de pygame también cierra el programa
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                salir = True

        # Sin mano delante, los servos conservan su último ángulo
        mano_3d.dibujar(pantalla, servos)
        pygame.display.flip()

        if cv2.waitKey(1) == ord("q") or salir:
            break

    camara.release()
    mano_3d.cerrar()
    pygame.quit()
    detector.close()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
