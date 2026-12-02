"""Regresión de fondos ilustrados, cámara, colisiones de borde y salto."""

from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import pygame  # noqa: E402

from scenes.game_scene import GameScene  # noqa: E402
from scenes.scene import SESSION  # noqa: E402
from systems.camera import Camera  # noqa: E402
from systems.input_state import InputState  # noqa: E402
from systems.physics import move_body  # noqa: E402
from world.background import (  # noqa: E402
    clear_background_cache,
    load_stage_background,
)
from world.game_world import GameWorld  # noqa: E402
from world.level import Level  # noqa: E402
from world.level_loader import level_count, load_level_data  # noqa: E402


class BackgroundIntegrationTests(unittest.TestCase):
    """Los cuatro niveles cargan su imagen y conservan un respaldo seguro."""

    @classmethod
    def setUpClass(cls) -> None:
        pygame.init()
        cls.screen = pygame.display.set_mode((800, 450))

    @classmethod
    def tearDownClass(cls) -> None:
        pygame.quit()

    def setUp(self) -> None:
        SESSION.start_level = 0
        clear_background_cache()

    def test_each_level_loads_its_prepared_background(self) -> None:
        for index in range(level_count()):
            data = load_level_data(index)
            self.assertTrue(
                data["background"].endswith("background.png"),
                f"nivel {index + 1} sin ruta de fondo",
            )
            surface = load_stage_background(
                data["background"], (data["width"], data["height"])
            )
            self.assertIsNotNone(surface, f"nivel {index + 1} sin fondo cargado")
            assert surface is not None
            self.assertEqual(surface.get_size(), (data["width"], data["height"]))

    def test_missing_background_returns_none(self) -> None:
        self.assertIsNone(
            load_stage_background(
                "assets/images/stages/no_existe/background.png", (800, 450)
            )
        )

    def test_level_uses_procedural_fallback_without_crashing(self) -> None:
        level = Level(0)
        level._stage_background = None
        camera = Camera((800, 450), (level.width, level.height))
        level.draw_background(self.screen, camera)
        level.draw_foreground(self.screen, camera)

    def test_draw_order_keeps_background_behind_gameplay(self) -> None:
        world = GameWorld(0)
        world.start("apolo")
        order: list[str] = []
        with (
            patch.object(
                world.level,
                "draw_background",
                side_effect=lambda *a: order.append("background"),
            ),
            patch.object(
                world.level,
                "draw_platforms",
                side_effect=lambda *a: order.append("platforms"),
            ),
            patch.object(
                world.player,
                "draw",
                side_effect=lambda *a: order.append("player"),
            ),
        ):
            world.draw(self.screen)

        self.assertLess(order.index("background"), order.index("platforms"))
        self.assertLess(order.index("platforms"), order.index("player"))


class CameraVisibilityTests(unittest.TestCase):
    """La visibilidad debe compararse en coordenadas de pantalla."""

    @classmethod
    def setUpClass(cls) -> None:
        pygame.init()

    @classmethod
    def tearDownClass(cls) -> None:
        pygame.quit()

    def test_right_side_platforms_remain_visible(self) -> None:
        camera = Camera((800, 450), (2600, 450))
        camera.snap_to(pygame.Rect(2560, 342, 26, 46))
        self.assertEqual(camera.x, 1800)
        self.assertTrue(camera.visible(pygame.Rect(1720, 388, 880, 62)))
        self.assertFalse(camera.visible(pygame.Rect(0, 388, 100, 62)))


class EdgeLandingRegressionTests(unittest.TestCase):
    """Aterrizar sobre el borde de una plataforma no debe teletransportar."""

    @classmethod
    def setUpClass(cls) -> None:
        pygame.init()

    @classmethod
    def tearDownClass(cls) -> None:
        pygame.quit()

    def test_landing_on_platform_edge_keeps_horizontal_position(self) -> None:
        class Body:
            def __init__(self) -> None:
                self.rect = pygame.Rect(950, 380, 26, 46)
                self.velocity = pygame.Vector2(230.0, 300.0)

        solids = [
            pygame.Rect(0, 388, 900, 62),
            pygame.Rect(900, 388, 60, 18),
            pygame.Rect(960, 388, 700, 62),
        ]
        body = Body()
        move_body(body, 1.0 / 60.0, solids)
        self.assertGreaterEqual(body.rect.x, 940)
        self.assertEqual(body.rect.bottom, 388)


class JumpInputTests(unittest.TestCase):
    """Saltar mientras se avanza y aceptar W/flecha arriba como salto."""

    @classmethod
    def setUpClass(cls) -> None:
        pygame.init()
        cls.screen = pygame.display.set_mode((800, 450))

    @classmethod
    def tearDownClass(cls) -> None:
        pygame.quit()

    def setUp(self) -> None:
        SESSION.start_level = 0

    def test_jump_while_moving_right(self) -> None:
        world = GameWorld(0)
        world.start("apolo")
        for _ in range(3):
            world.update(1.0 / 60.0, InputState())
        start_y = world.player.rect.y

        world.update(
            1.0 / 60.0,
            InputState(move_axis=1.0, jump_pressed=True),
        )
        self.assertLess(world.player.velocity.y, 0.0)
        self.assertFalse(world.player.on_ground)
        self.assertLess(world.player.rect.y, start_y)

    def test_w_and_up_keys_queue_a_jump(self) -> None:
        scene = GameScene()
        scene.on_enter()
        scene._start("apolo")
        for key in (pygame.K_w, pygame.K_UP):
            scene._world.player.reset(*scene._world.level.player_spawn)
            for _ in range(3):
                scene.update(1.0 / 60.0)
            scene.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key))
            scene.update(1.0 / 60.0)
            self.assertLess(
                scene._world.player.velocity.y,
                0.0,
                f"la tecla {key} no inició el salto",
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
