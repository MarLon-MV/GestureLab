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
    # Dirección del segmento b->a (atan2 recibe primero la y)
    angulo_a = math.atan2(a[1] - b[1], a[0] - b[0])
    # Dirección del segmento b->c
    angulo_c = math.atan2(c[1] - b[1], c[0] - b[0])
    # Diferencia entre las dos direcciones, en grados y sin signo
    angulo = math.degrees(angulo_c - angulo_a)
    angulo = abs(angulo)
    # Nos quedamos con el ángulo más pequeño
    if angulo > 180:
        angulo = 360 - angulo
    return angulo


def calcular_angulos_servos(landmarks, ancho, alto):
    angulos = {}
    for dedo, (base, medio, punta) in PUNTOS_ANGULO.items():
        # Puntos en píxeles (si no, la imagen deforma los ángulos)
        a = (landmarks[base].x * ancho, landmarks[base].y * alto)
        b = (landmarks[medio].x * ancho, landmarks[medio].y * alto)
        c = (landmarks[punta].x * ancho, landmarks[punta].y * alto)
        # Ángulo de la articulación media
        angulo = calcular_angulo(a, b, c)
        # Dedo recto (180) = servo 0; cuanto más doblado, más sube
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
