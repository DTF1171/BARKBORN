"""Punto de entrada y bucle principal de BARKBORN."""

import sys

import pygame

WINDOW_WIDTH = 800
WINDOW_HEIGHT = 450
WINDOW_SIZE = (WINDOW_WIDTH, WINDOW_HEIGHT)
WINDOW_TITLE = "BARKBORN"
FPS = 60
BACKGROUND_COLOR = (0, 0, 0)


def create_window() -> pygame.Surface:
    """Crea la ventana del juego y establece su título."""
    screen = pygame.display.set_mode(WINDOW_SIZE)
    pygame.display.set_caption(WINDOW_TITLE)
    return screen


def process_events() -> bool:
    """Procesa los eventos y devuelve False cuando se solicita cerrar."""
    running = True

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    return running


def run_game(screen: pygame.Surface) -> None:
    """Ejecuta el bucle principal hasta que se cierre la ventana."""
    clock = pygame.time.Clock()
    running = True

    while running:
        running = process_events()
        screen.fill(BACKGROUND_COLOR)
        pygame.display.flip()
        clock.tick(FPS)


def main() -> int:
    """Inicializa Pygame, ejecuta el juego y libera los recursos."""
    try:
        pygame.init()
        screen = create_window()
        run_game(screen)
    except pygame.error as error:
        print(
            f"BARKBORN: no se pudo inicializar la ventana: {error}",
            file=sys.stderr,
        )
        return 1
    finally:
        pygame.quit()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
