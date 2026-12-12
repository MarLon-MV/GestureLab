import pygame


def main():
    pygame.init()
    pantalla = pygame.display.set_mode((600, 500))
    pygame.display.set_caption("Mano simulada")
    reloj = pygame.time.Clock()

    funcionando = True
    while funcionando:
        # Revisa lo que ha pasado: la X de la ventana lanza el evento QUIT
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                funcionando = False

        # Borra el fotograma anterior pintando el fondo
        pantalla.fill((30, 30, 30))
        # Círculo de prueba: color, centro (x, y) y radio
        pygame.draw.circle(pantalla, (0, 255, 0), (300, 250), 40)
        # Enseña en la ventana lo que se ha dibujado
        pygame.display.flip()
        reloj.tick(30)   # máximo 30 vueltas por segundo

    pygame.quit()


if __name__ == "__main__":
    main()
