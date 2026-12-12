# Mano 3D de prueba.
# El modelo (modelos/handbot/) es de Devashish Harsh, licencia MIT:
# https://github.com/DevashishHarsh/OpenCV-HandBot
# Este código, que lo conecta con los servos, es propio de GestureLab.
import os

import numpy as np
import pybullet as p
import pygame

CARPETA_PROYECTO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUTA_MODELO_3D = os.path.join(
    CARPETA_PROYECTO, "modelos", "handbot", "HandBot.urdf")

# dedo -> números de sus 3 articulaciones en el modelo
ARTICULACIONES = {
    "menique": (5, 6, 7),
    "anular": (8, 9, 10),
    "corazon": (11, 12, 13),
    "indice": (14, 15, 16),
    "pulgar": (17, 18, 19),
}

ANCHO, ALTO = 600, 500
# Se dibuja más pequeño y se amplía: así va bastante más rápido
ANCHO_3D, ALTO_3D = 420, 350
FONDO = (30, 30, 30)


def dibujar_barras(pantalla, servos):
    fuente = pygame.font.Font(None, 22)
    y = 20
    for nombre, servo in servos.items():
        texto = fuente.render(nombre, True, (200, 200, 200))
        pantalla.blit(texto, (440, y))
        # Barra gris de fondo y, encima, la parte proporcional al ángulo
        largo = int(70 * servo.angulo / servo.angulo_max)
        pygame.draw.rect(pantalla, (70, 70, 70), (510, y + 3, 70, 9))
        pygame.draw.rect(pantalla, (80, 200, 160), (510, y + 3, largo, 9))
        y += 22


class Mano3D:
    def __init__(self):
        # DIRECT: PyBullet calcula y dibuja en memoria, sin abrir ventana
        self.cliente = p.connect(p.DIRECT)
        self.modelo = p.loadURDF(RUTA_MODELO_3D, useFixedBase=True)
        # Desde dónde mira la cámara virtual
        self.vista = p.computeViewMatrixFromYawPitchRoll(
            cameraTargetPosition=(0.04, 0.01, 0.09), distance=0.46,
            yaw=20, pitch=-10, roll=0, upAxisIndex=2)
        self.lente = p.computeProjectionMatrixFOV(
            fov=40, aspect=ANCHO / ALTO, nearVal=0.01, farVal=5)

    def mover(self, servos):
        for dedo, articulaciones in ARTICULACIONES.items():
            servo = servos[dedo]
            proporcion = servo.angulo / servo.angulo_max
            for numero in articulaciones:
                # Límites de la articulación (en radianes) según el modelo.
                # Unas se doblan en positivo y otras en negativo
                datos = p.getJointInfo(self.modelo, numero)
                minimo, maximo = datos[8], datos[9]
                tope = maximo if maximo > 0 else minimo
                p.resetJointState(self.modelo, numero, proporcion * tope)

    def dibujar(self, pantalla, servos):
        self.mover(servos)
        respuesta = p.getCameraImage(
            ANCHO_3D, ALTO_3D, self.vista, self.lente,
            lightDirection=(1, 1, 1), renderer=p.ER_TINY_RENDERER)
        # Llega como RGBA; pygame solo necesita RGB
        pixeles = np.reshape(respuesta[2], (ALTO_3D, ANCHO_3D, 4))
        pixeles = pixeles[:, :, :3].astype(np.uint8)
        # La "máscara" vale -1 donde no hay modelo: ahí ponemos el fondo
        mascara = np.reshape(respuesta[4], (ALTO_3D, ANCHO_3D))
        pixeles[mascara < 0] = FONDO
        # Se invierte en horizontal para que sea un espejo, como la cámara
        pixeles = np.ascontiguousarray(pixeles[:, ::-1])
        superficie = pygame.image.frombuffer(
            pixeles.tobytes(), (ANCHO_3D, ALTO_3D), "RGB")
        pantalla.blit(
            pygame.transform.smoothscale(superficie, (ANCHO, ALTO)), (0, 0))
        dibujar_barras(pantalla, servos)

    def cerrar(self):
        p.disconnect(self.cliente)
