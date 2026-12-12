import math

# dedo -> (base, articulación media, punta)
PUNTOS_ANGULO = {
    "pulgar": (2, 3, 4),
    "indice": (5, 6, 8),
    "corazon": (9, 10, 12),
    "anular": (13, 14, 16),
    "menique": (17, 18, 20),
}


def calcular_angulo(a, b, c):
    # a, b, c son tuplas (x, y). Devuelve el ángulo en b, entre 0 y 180
    # TODO 1: dirección de b->a con math.atan2(dy, dx)
    angulo_a = math.atan2(a[1] - b[1], a[0] - b[0])
    # TODO 2: dirección de b->c
    angulo_c = math.atan2(c[1] - b[1], c[0] - b[0])
    # TODO 3: resta, pasa a grados y quita el signo
    angulo = math.degrees(angulo_c - angulo_a)
    angulo = abs(angulo)
    # TODO 4: si pasa de 180, usa 360 - angulo
    if angulo > 180:
        angulo = 360 - angulo
    # TODO 5: devuelve el ángulo
    return angulo


def calcular_angulos_servos(landmarks, ancho, alto):
    angulos = {}
    for dedo, (base, medio, punta) in PUNTOS_ANGULO.items():
        # TODO 1: crea las tuplas a, b y c en PÍXELES a partir de
        #         landmarks[base], landmarks[medio] y landmarks[punta]
        #         (x * ancho, y * alto)
        a = (landmarks[base].x * ancho, landmarks[base].y * alto)
        b = (landmarks[medio].x * ancho, landmarks[medio].y * alto)
        c = (landmarks[punta].x * ancho, landmarks[punta].y * alto)
        # TODO 2: calcula el ángulo de la articulación con calcular_angulo
        angulo = calcular_angulo(a, b, c)
        # TODO 3: guarda en angulos[dedo] el ángulo del servo (180 - ángulo)
        angulos[dedo] = 180 - angulo
    return angulos


def calibrar(medido, recto, doblado, angulo_min, angulo_max):
    # Qué parte del recorrido lleva el dedo: 0 = recto, 1 = doblado del todo
    proporcion = (medido - recto) / (doblado - recto)
    angulo = angulo_min + proporcion * (angulo_max - angulo_min)
    # Recorta para no salirse de los límites del servo
    return max(angulo_min, min(angulo, angulo_max))


if __name__ == "__main__":
    print(calcular_angulo((0, 0), (1, 0), (2, 0)))  # recto: 180
    print(calcular_angulo((0, 0), (1, 0), (1, 1)))  # doblado: 90
