"""Pruebas de la Fase 004B: interfaces ilustradas, ratón, recursos y efectos."""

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

from scenes.credits_scene import CreditsScene  # noqa: E402
from scenes.game_scene import GameScene  # noqa: E402
from scenes.help_scene import HelpScene  # noqa: E402
from scenes.level_select_scene import LevelSelectScene  # noqa: E402
from scenes.main_menu_scene import MainMenuScene  # noqa: E402
from scenes.scene import SESSION, SceneAction, SceneName  # noqa: E402
from scenes.scores_scene import ScoresScene  # noqa: E402
from ui import assets, theme  # noqa: E402
from world.game_world import GameWorld  # noqa: E402


def mouse_motion(pos: tuple[int, int]) -> pygame.event.Event:
    return pygame.event.Event(pygame.MOUSEMOTION, pos=pos)


def mouse_click(pos: tuple[int, int]) -> pygame.event.Event:
    return pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pos, button=1)


class InterfacePhase004BTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        pygame.init()
        cls.screen = pygame.display.set_mode(theme.WINDOW_SIZE)

    @classmethod
    def tearDownClass(cls) -> None:
        pygame.quit()

    def setUp(self) -> None:
        SESSION.start_level = 0
        SESSION.last_outcome = ""
        assets.clear_cache()

    def tearDown(self) -> None:
        assets.clear_cache()

    def test_screen_backgrounds_are_real_scaled_and_cached(self) -> None:
        for name in ("main_menu", "level_select", "help", "scores", "credits", "companion_select"):
            with self.subTest(pantalla=name):
                fondo = assets.load_screen_background(name)
                self.assertTrue(fondo.available)
                self.assertEqual(fondo.surface.get_size(), theme.WINDOW_SIZE)
                self.assertIs(fondo, assets.load_screen_background(name))

    def test_missing_screen_assets_have_safe_fallbacks(self) -> None:
        inexistente = PROJECT_ROOT / "__pantallas_que_no_existen__"
        with patch.object(assets, "SCREENS_DIR", inexistente):
            for name in assets.SCREEN_FILES:
                fondo = assets.load_screen_background(name)
                self.assertFalse(fondo.available)
                self.assertTrue(fondo.aviso)
                self.assertEqual(fondo.surface.get_size(), theme.WINDOW_SIZE)

            escenas = (MainMenuScene(), LevelSelectScene(), HelpScene(), ScoresScene(), CreditsScene())
            for escena in escenas:
                escena.on_enter()
                escena.draw(self.screen)
            selector = GameScene()
            selector.on_enter()
            selector.draw(self.screen)

    def test_dahiana_profile_is_loaded_and_circular(self) -> None:
        retrato = assets.load_circular_portrait(assets.PROFILE_DAHIANA, 44)
        self.assertIsNotNone(retrato)
        assert retrato is not None
        self.assertEqual(retrato.get_size(), (44, 44))
        self.assertEqual(retrato.get_at((0, 0)).a, 0)
        self.assertGreater(retrato.get_at((22, 22)).a, 0)

    def test_main_menu_supports_keyboard_and_mouse(self) -> None:
        escena = MainMenuScene()
        escena.on_enter()
        escena.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN))
        self.assertEqual(escena._index, 1)

        destinos = (
            SceneName.GAME,
            SceneName.LEVEL_SELECT,
            SceneName.SCORES,
            SceneName.HELP,
            SceneName.CREDITS,
        )
        for indice, destino in enumerate(destinos):
            with self.subTest(opcion=escena._buttons[indice].label):
                comando = escena.handle_event(mouse_click(escena._buttons[indice].rect.center))
                self.assertIsNotNone(comando)
                assert comando is not None
                self.assertIs(comando.target, destino)

        boton = escena._buttons[2]
        escena.handle_event(mouse_motion(boton.rect.center))
        self.assertEqual(escena._index, 2)
        comando = escena.handle_event(mouse_click(boton.rect.center))
        self.assertIsNotNone(comando)
        assert comando is not None
        self.assertIs(comando.target, SceneName.SCORES)

        salir = escena._buttons[-1]
        comando = escena.handle_event(mouse_click(salir.rect.center))
        self.assertIsNotNone(comando)
        assert comando is not None
        self.assertIs(comando.action, SceneAction.QUIT)

    def test_level_card_mouse_activation_preserves_session_rule(self) -> None:
        escena = LevelSelectScene()
        escena.on_enter()
        tarjeta = escena._cards[3]
        escena.handle_event(mouse_motion(tarjeta.rect.center))
        self.assertEqual(escena._index, 3)
        comando = escena.handle_event(mouse_click(tarjeta.rect.center))
        self.assertIsNotNone(comando)
        assert comando is not None
        self.assertIs(comando.target, SceneName.GAME)
        self.assertEqual(SESSION.start_level, 3)

    def test_secondary_scenes_return_with_mouse(self) -> None:
        for escena in (HelpScene(), ScoresScene(), CreditsScene()):
            with self.subTest(escena=type(escena).__name__):
                escena.on_enter()
                escena.handle_event(mouse_motion(escena._back.rect.center))
                comando = escena.handle_event(mouse_click(escena._back.rect.center))
                self.assertIsNotNone(comando)
                assert comando is not None
                self.assertIs(comando.target, SceneName.MAIN_MENU)

    def test_scores_empty_state_is_illustrated_and_safe(self) -> None:
        escena = ScoresScene()
        with patch("scenes.scores_scene.load_scores", return_value=[]):
            escena.on_enter()
        self.assertEqual(escena.records, [])
        escena.draw(self.screen)

    def test_companion_art_and_mouse_selection(self) -> None:
        escena = GameScene()
        escena.on_enter()
        self.assertTrue(escena._hud._select_background.available)
        escena.draw(self.screen)

        escena.handle_event(mouse_motion((650, 240)))
        self.assertEqual(escena._select_index, 1)
        escena.handle_event(mouse_click((650, 240)))
        self.assertEqual(escena._world.selected_kind, "luna")
        self.assertIsNotNone(escena._world.companion)
        escena.draw(self.screen)

    def test_portal_and_ambient_effects_render(self) -> None:
        mundo = GameWorld(0)
        mundo.start("apolo")
        mundo.player.rect.x = mundo.level.goal_rect.x - 50
        mundo.camera.snap_to(mundo.player.rect)
        mundo.level.draw_goal(self.screen, mundo.camera, 1.25)
        for indice in range(4):
            mundo.load_level(indice)
            mundo.level.draw_ambient(self.screen, mundo.camera, 1.25)


if __name__ == "__main__":
    unittest.main(verbosity=2)
