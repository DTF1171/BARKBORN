"""Genera capturas de evidencia de todas las pantallas de BARKBORN.

Uso:
    py -3.13 tools/capture_screenshots.py

Las imágenes se guardan en ``docs/screenshots/`` y se usan como evidencia
visual en el GDD y el README. El script funciona con el driver ``dummy`` de
SDL, por lo que no necesita abrir una ventana real.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import pygame  # noqa: E402

from scenes.credits_scene import CreditsScene  # noqa: E402
from scenes.game_scene import GameScene  # noqa: E402
from scenes.help_scene import HelpScene  # noqa: E402
from scenes.level_select_scene import LevelSelectScene  # noqa: E402
from scenes.main_menu_scene import MainMenuScene  # noqa: E402
from scenes.scores_scene import ScoresScene  # noqa: E402
from scenes.title_scene import TitleScene  # noqa: E402
from systems.input_state import InputState  # noqa: E402
from ui import theme  # noqa: E402
from world.game_world import GameWorld, WorldState  # noqa: E402

OUTPUT = PROJECT_ROOT / "docs" / "screenshots"


def save(surface: pygame.Surface, name: str) -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    pygame.image.save(surface, str(OUTPUT / name))
    print(f"captura: {OUTPUT / name}")


def advance(scene: GameScene, seconds: float, axis: float = 0.0) -> None:
    steps = max(1, int(seconds * 60))
    for _ in range(steps):
        scene.update(1.0 / 60.0, InputState(move_axis=axis))


def game_at(level: int, x: int) -> GameScene:
    scene = GameScene()
    scene.on_enter()
    scene._world = GameWorld(level)
    scene._world.start("apolo")
    scene._world.player.rect.x = x
    scene._world.camera.snap_to(scene._world.player.rect)
    advance(scene, 0.6)
    scene.draw(pygame.display.get_surface())
    return scene


def main() -> int:
    pygame.init()
    screen = pygame.display.set_mode(theme.WINDOW_SIZE)

    title = TitleScene()
    title.update(0.4)
    title.draw(screen)
    save(screen, "01_titulo.png")

    menu = MainMenuScene()
    menu.on_enter()
    menu.draw(screen)
    save(screen, "02_menu_principal.png")

    levels = LevelSelectScene()
    levels.on_enter()
    levels.draw(screen)
    save(screen, "03_seleccion_nivel.png")

    scores = ScoresScene()
    scores.on_enter()
    scores.draw(screen)
    save(screen, "04_puntajes.png")

    help_scene = HelpScene()
    help_scene.draw(screen)
    save(screen, "05_ayuda.png")

    credits = CreditsScene()
    credits.draw(screen)
    save(screen, "06_creditos.png")

    game = GameScene()
    game.on_enter()
    game.draw(screen)
    save(screen, "07_seleccion_companero.png")

    gameplay = game_at(0, 520)
    gameplay.draw(screen)
    save(screen, "08_gameplay_pacifico.png")

    gameplay._paused = True
    gameplay.draw(screen)
    save(screen, "09_pausa.png")

    gameplay._paused = False
    gameplay._world.state = WorldState.LEVEL_COMPLETE
    gameplay.draw(screen)
    save(screen, "10_nivel_completado.png")

    gameplay._world.state = WorldState.DEAD
    gameplay.draw(screen)
    save(screen, "11_derrota.png")

    gameplay._world.state = WorldState.PLAYING
    gameplay._campaign_complete = True
    gameplay.draw(screen)
    save(screen, "12_campana_completada.png")

    for index, name in enumerate(
        ("13_gameplay_amazonas.png", "14_gameplay_paramo.png", "15_gameplay_tatacoa.png")
    ):
        scene = game_at(index + 1, 520)
        scene.draw(screen)
        save(screen, name)

    portal = game_at(0, 2470)
    portal.draw(screen)
    save(screen, "16_portal_animado.png")

    accion = game_at(0, 520)
    for _ in range(8):
        accion.update(1.0 / 60.0, InputState(move_axis=1.0, shoot=True))
    accion.draw(screen)
    save(screen, "17_accion_run_gun.png")

    pygame.quit()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
