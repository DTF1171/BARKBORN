"""Punto de entrada y bucle principal de BARKBORN."""

import sys

import pygame

from scenes.credits_scene import CreditsScene
from scenes.game_scene import GameScene
from scenes.help_scene import HelpScene
from scenes.level_select_scene import LevelSelectScene
from scenes.main_menu_scene import MainMenuScene
from scenes.scores_scene import ScoresScene
from scenes.scene import SceneName
from scenes.scene_manager import SceneManager
from scenes.title_scene import TitleScene
from ui import theme

WINDOW_WIDTH = theme.WINDOW_WIDTH
WINDOW_HEIGHT = theme.WINDOW_HEIGHT
WINDOW_SIZE = theme.WINDOW_SIZE
WINDOW_TITLE = theme.WINDOW_TITLE
FPS = theme.FPS
BACKGROUND_COLOR = theme.BACKGROUND_COLOR


def create_window() -> pygame.Surface:
    """Crea la ventana del juego y establece su título."""
    screen = pygame.display.set_mode(WINDOW_SIZE)
    pygame.display.set_caption(WINDOW_TITLE)
    return screen


def create_scene_manager(screen: pygame.Surface) -> SceneManager:
    """Compone el registro de escenas y crea el gestor."""
    scenes = {
        SceneName.TITLE: TitleScene(),
        SceneName.MAIN_MENU: MainMenuScene(),
        SceneName.HELP: HelpScene(),
        SceneName.CREDITS: CreditsScene(),
        SceneName.LEVEL_SELECT: LevelSelectScene(),
        SceneName.SCORES: ScoresScene(),
        SceneName.GAME: GameScene(),
    }
    return SceneManager(scenes, SceneName.TITLE, screen.get_size())


def process_events(scene_manager: SceneManager) -> bool:
    """Procesa los eventos y devuelve False cuando se solicita cerrar."""
    for event in pygame.event.get():
        if scene_manager.handle_event(event) is False:
            return False
    return True


def run_game(screen: pygame.Surface) -> None:
    """Ejecuta el bucle principal hasta que se cierre la ventana."""
    clock = pygame.time.Clock()
    scene_manager = create_scene_manager(screen)
    running = True

    while running:
        dt = clock.tick(FPS) / 1000.0
        running = process_events(scene_manager)
        if not running:
            break

        scene_manager.update(dt)
        screen.fill(BACKGROUND_COLOR)
        scene_manager.draw(screen)
        pygame.display.flip()


def main() -> int:
    """Inicializa Pygame, ejecuta el juego y libera los recursos."""
    try:
        pygame.init()
        screen = create_window()
        run_game(screen)
    except pygame.error as error:
        print(
            f"BARKBORN: error de Pygame: {error}",
            file=sys.stderr,
        )
        return 1
    finally:
        pygame.quit()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
