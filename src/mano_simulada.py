import math

import pygame

from actuadores import ActuadorServo
from configuracion import cargar_configuracion, RUTA_CONFIG

# dedo -> punto (x, y) donde nace
BASES = {
    "pulgar": (180, 400),
    "indice": (220, 300),
    "corazon": (280, 300),
    "anular": (340, 300),
    "menique": (400, 300),
}


def dibujar_dedo(pantalla, base, angulo):
    base_x, base_y = base
    # Articulación: 100 píxeles por encima de la base
    articulacion = (base_x, base_y - 100)
    # sin y cos trabajan en radianes
    angulo_rad = math.radians(angulo)
    # La punta gira alrededor de la articulación (la y crece hacia abajo)
    punta = (articulacion[0] + 80 * math.sin(angulo_rad),
             articulacion[1] - 80 * math.cos(angulo_rad))
    # Segmento fijo, de la base a la articulación
    pygame.draw.line(pantalla, (255, 0, 0), base, articulacion, 30)
    # Segmento que se dobla
    pygame.draw.line(pantalla, (0, 255, 0), articulacion, punta, 18)


def crear_servos(config):
    servos = {}
    for nombre, datos in config["servos"].items():
        # Un servo por cada dedo del config
        servos[nombre] = ActuadorServo(
            nombre, datos["angulo_min"], datos["angulo_max"])
    return servos


def dibujar_mano_simulada(pantalla, servos):
    # Palma: (x, y, ancho, alto)
    pygame.draw.rect(pantalla, (100, 100, 100), (190, 290, 240, 140))
    # Cada dedo en su sitio y con el ángulo de su servo
    for nombre, servo in servos.items():
        dibujar_dedo(pantalla, BASES[nombre], servo.angulo)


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
