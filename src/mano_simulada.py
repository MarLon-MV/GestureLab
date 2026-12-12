import math

import pygame

from actuadores import ActuadorServo


def dibujar_dedo(pantalla, base, angulo):
    base_x, base_y = base
    # articulacion = tupla (x, y) 100 píxeles por encima de la base
    articulacion = (base_x, base_y - 100)
    # pasa angulo a radianes con math.radians
    angulo_rad = math.radians(angulo)
    # calcula la punta (largo = 80):
    #         x = articulacion_x + largo * sin, y = articulacion_y - largo * cos
    punta = (articulacion[0] + 80 * math.sin(angulo_rad),
             articulacion[1] - 80 * math.cos(angulo_rad))
    # línea base -> articulacion, grosor 30
    #         pygame.draw.line(pantalla, color, inicio, fin, grosor)
    pygame.draw.line(pantalla, (255, 0, 0), base, articulacion, 30)
    # línea articulacion -> punta, otro color y grosor 18
    pygame.draw.line(pantalla, (0, 255, 0), articulacion, punta, 18)


def main():
    pygame.init()
    pantalla = pygame.display.set_mode((600, 500))
    pygame.display.set_caption("Mano simulada")
    reloj = pygame.time.Clock()
    servo = ActuadorServo("indice")

    funcionando = True
    while funcionando:
        # Revisa lo que ha pasado: la X de la ventana lanza el evento QUIT
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                funcionando = False
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_UP:
                    # Sube 10 grados, como mucho hasta el máximo del servo
                    servo.ejecutar(min(servo.angulo + 10, servo.angulo_max))
                if evento.key == pygame.K_DOWN:
                    # Baja 10 grados, como poco hasta el mínimo del servo
                    servo.ejecutar(max(servo.angulo - 10, servo.angulo_min))

        # Borra el fotograma anterior pintando el fondo
        pantalla.fill((30, 30, 30))
        dibujar_dedo(pantalla, (300, 400), servo.angulo)
        # Enseña en la ventana lo que se ha dibujado
        pygame.display.flip()
        reloj.tick(30)   # máximo 30 vueltas por segundo

    pygame.quit()


if __name__ == "__main__":
    main()
