import math

import pygame

from actuadores import ActuadorServo
from configuracion import cargar_configuracion, RUTA_CONFIG

# Colores en RGB
PIEL = (232, 184, 148)
BORDE = (150, 100, 75)
UNA = (250, 220, 205)

# dedo -> (base, largo de las 3 falanges, inclinación en grados, grosor)
FORMA_DEDOS = {
    "indice": ((232, 285), (68, 48, 38), -6, 42),
    "corazon": ((283, 275), (76, 55, 40), -1, 44),
    "anular": ((334, 282), (70, 50, 38), 5, 42),
    "menique": ((381, 300), (54, 38, 34), 12, 36),
}

# El pulgar va aparte: no se dobla hacia delante, sino sobre la palma
BASE_PULGAR = (225, 385)
LARGOS_PULGAR = (62, 50, 40)
# Grados que gira cada falange del pulgar cuando el servo está a 180
GIROS_PULGAR = (50, 130, 220)

PALMA = [(208, 285), (260, 268), (345, 272), (403, 298),
         (392, 400), (360, 440), (260, 440), (210, 400)]


def dibujar_tramo(pantalla, inicio, fin, grosor, color):
    # Una línea con un círculo en cada extremo queda redondeada
    pygame.draw.line(pantalla, color, inicio, fin, grosor)
    pygame.draw.circle(pantalla, color, inicio, grosor // 2)
    pygame.draw.circle(pantalla, color, fin, grosor // 2)


def dibujar_falanges(pantalla, puntos, grosor):
    for i in range(3):
        # Cada falange es un poco más fina que la anterior
        ancho = grosor - i * 4
        # Primero el borde (más ancho) y encima la piel
        dibujar_tramo(pantalla, puntos[i], puntos[i + 1], ancho + 6, BORDE)
        dibujar_tramo(pantalla, puntos[i], puntos[i + 1], ancho, PIEL)
        # Articulación
        pygame.draw.circle(pantalla, BORDE, puntos[i], 4)
    # Uña en la punta
    pygame.draw.circle(pantalla, UNA, puntos[3], 9)


def dibujar_dedo(pantalla, base, largos, inclinacion, grosor, angulo):
    x, y = base
    puntos = [base]
    direccion = math.radians(inclinacion)

    for i in range(3):
        # Cada falange se dobla más que la anterior
        doblado = math.radians(angulo * 0.45 * (i + 1))
        # Escorzo: al doblarse hacia nosotros se ve más corta.
        # Pasados los 90 grados el coseno es negativo y baja hacia la palma
        visible = largos[i] * math.cos(doblado)
        x += visible * math.sin(direccion)
        y -= visible * math.cos(direccion)
        puntos.append((x, y))

    dibujar_falanges(pantalla, puntos, grosor)


def dibujar_pulgar(pantalla, angulo):
    x, y = BASE_PULGAR
    puntos = [BASE_PULGAR]

    for i in range(3):
        # Empieza apuntando a la izquierda (-55) y gira hacia la palma
        direccion = math.radians(-55 + angulo / 180 * GIROS_PULGAR[i])
        x += LARGOS_PULGAR[i] * math.sin(direccion)
        y -= LARGOS_PULGAR[i] * math.cos(direccion)
        puntos.append((x, y))

    dibujar_falanges(pantalla, puntos, 48)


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


def crear_servos(config):
    servos = {}
    for nombre, datos in config["servos"].items():
        # Un servo por cada dedo del config
        servos[nombre] = ActuadorServo(
            nombre, datos["angulo_min"], datos["angulo_max"])
    return servos


def dibujar_mano_simulada(pantalla, servos):
    # La palma va primero para que los dedos queden encima
    pygame.draw.polygon(pantalla, PIEL, PALMA)
    pygame.draw.polygon(pantalla, BORDE, PALMA, 3)

    for nombre, (base, largos, inclinacion, grosor) in FORMA_DEDOS.items():
        dibujar_dedo(pantalla, base, largos, inclinacion,
                     grosor, servos[nombre].angulo)
    # El pulgar el último: pasa por delante de los demás
    dibujar_pulgar(pantalla, servos["pulgar"].angulo)
    dibujar_barras(pantalla, servos)


def main():
    pygame.init()
    pantalla = pygame.display.set_mode((600, 500))
    pygame.display.set_caption("Mano simulada")
    reloj = pygame.time.Clock()
    servos = crear_servos(cargar_configuracion(RUTA_CONFIG))

    funcionando = True
    while funcionando:
        # Revisa lo que ha pasado: la X de la ventana lanza el evento QUIT
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                funcionando = False
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_UP:
                    # Dobla todos los dedos 10 grados, sin pasar del máximo
                    for servo in servos.values():
                        servo.ejecutar(
                            min(servo.angulo + 10, servo.angulo_max))
                if evento.key == pygame.K_DOWN:
                    # Estira todos los dedos 10 grados, sin bajar del mínimo
                    for servo in servos.values():
                        servo.ejecutar(
                            max(servo.angulo - 10, servo.angulo_min))

        # Borra el fotograma anterior pintando el fondo
        pantalla.fill((30, 30, 30))
        dibujar_mano_simulada(pantalla, servos)
        # Enseña en la ventana lo que se ha dibujado
        pygame.display.flip()
        reloj.tick(30)   # máximo 30 vueltas por segundo

    pygame.quit()


if __name__ == "__main__":
    main()
