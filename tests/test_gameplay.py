"""Pruebas automatizadas de la Fase 003: protagonista, compañeros y mundo."""

from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import pygame  # noqa: E402

import main  # noqa: E402
from entities.companion import ABILITY_COOLDOWN  # noqa: E402
from entities.enemy import Enemy  # noqa: E402
from scenes.scene import SceneName  # noqa: E402
from systems.input_state import InputState  # noqa: E402
from world.game_world import GameWorld, WorldState  # noqa: E402


def key_down(key: int) -> pygame.event.Event:
    return pygame.event.Event(pygame.KEYDOWN, key=key)


class GameplayPhase003Tests(unittest.TestCase):
    """Verifica las 10 pruebas obligatorias de la Fase 003."""

    @classmethod
    def setUpClass(cls) -> None:
        pygame.init()
        cls.screen = pygame.display.set_mode((800, 450))

    @classmethod
    def tearDownClass(cls) -> None:
        pygame.quit()

    def test_01_startup_and_transition_to_game_scene(self) -> None:
        manager = main.create_scene_manager(self.screen)
        self.assertIs(manager.current_scene, SceneName.TITLE)

        # Cualquier tecla pasa al menú principal tras el fundido.
        manager.handle_event(key_down(pygame.K_SPACE))
        manager.update(1.0)
        self.assertIs(manager.current_scene, SceneName.MAIN_MENU)

        # JUGAR es la primera opción: Enter abre GameScene en modo selección.
        manager.handle_event(key_down(pygame.K_RETURN))
        manager.update(1.0)
        self.assertIs(manager.current_scene, SceneName.GAME)

        game_scene = manager._active
        self.assertIs(game_scene._world.state, WorldState.SELECT)

        # Confirmar compañero inicia la partida jugable.
        manager.handle_event(key_down(pygame.K_RETURN))
        self.assertIs(game_scene._world.state, WorldState.PLAYING)
        game_scene.draw(self.screen)

    def test_02_horizontal_movement_left_and_right(self) -> None:
        world = GameWorld()
        world.start("apolo")
        x_inicial = world.player.rect.x

        for _ in range(30):
            world.update(1 / 60, InputState(move_axis=1.0))
        x_derecha = world.player.rect.x
        self.assertGreater(x_derecha, x_inicial)
        self.assertEqual(world.player.facing, 1)

        for _ in range(30):
            world.update(1 / 60, InputState(move_axis=-1.0))
        self.assertLess(world.player.rect.x, x_derecha)
        self.assertEqual(world.player.facing, -1)

    def test_03_jump_gravity_and_no_infinite_jump(self) -> None:
        world = GameWorld()
        world.start("apolo")
        world.update(1 / 60, InputState())
        self.assertTrue(world.player.on_ground)
        suelo_y = world.player.rect.y

        # Primer salto desde el suelo.
        world.update(1 / 60, InputState(jump_pressed=True))
        self.assertFalse(world.player.on_ground)
        self.assertLess(world.player.velocity.y, 0.0)
        y_en_aire = world.player.rect.y

        # Intentar saltar de nuevo en el aire no reinicia el impulso vertical.
        vy_antes = world.player.velocity.y
        world.update(1 / 60, InputState(jump_pressed=True))
        self.assertGreater(world.player.velocity.y, vy_antes)

        # La gravedad devuelve a Dahiana al suelo y aterriza.
        for _ in range(90):
            world.update(1 / 60, InputState())
        self.assertTrue(world.player.on_ground)
        self.assertEqual(world.player.rect.y, suelo_y)
        self.assertLess(y_en_aire, suelo_y)

    def test_04_platform_collisions_vertical_and_horizontal(self) -> None:
        world = GameWorld()
        world.start("apolo")
        plataforma = world.level.platforms[3]  # (280, 300, 170, 20)

        # Caída sobre una plataforma elevada.
        world.player.rect.midbottom = (plataforma.centerx, plataforma.top - 40)
        world.player.velocity.update(0.0, 0.0)
        for _ in range(45):
            world.update(1 / 60, InputState())
        self.assertTrue(world.player.on_ground)
        self.assertEqual(world.player.rect.bottom, plataforma.top)

        # Colisión lateral contra el borde de una plataforma.
        world.player.rect.midright = (plataforma.left - 4, plataforma.centery)
        world.player.velocity.update(0.0, 0.0)
        world.update(1 / 60, InputState(move_axis=1.0))
        self.assertLessEqual(world.player.rect.right, plataforma.left)

    def test_05_shooting_and_enemy_elimination(self) -> None:
        world = GameWorld()
        world.start("apolo")
        enemigo = Enemy(
            world.player.rect.right + 90,
            world.player.rect.bottom - 30,
            patrol=0,
        )
        world.enemies = [enemigo]

        # Dos disparos eliminan al enemigo (2 puntos de vida) y limpian la zona.
        for _ in range(90):
            world.update(1 / 60, InputState(shoot=True))
            if not enemigo.alive:
                break

        self.assertFalse(enemigo.alive)
        self.assertEqual(world.enemies_remaining, 0)
        self.assertIs(world.state, WorldState.CLEARED)

    def test_06_companion_follow_apolo_and_luna(self) -> None:
        for kind in ("apolo", "luna"):
            world = GameWorld()
            world.start(kind)
            assert world.companion is not None
            x_inicial = world.companion.rect.x

            for _ in range(90):
                world.update(1 / 60, InputState(move_axis=1.0))

            self.assertGreater(world.companion.rect.x, x_inicial)
            distancia = abs(
                world.player.rect.centerx - world.companion.rect.centerx
            )
            self.assertLess(distancia, 110)

    def test_07_companion_abilities_apolo_and_luna(self) -> None:
        # Apolo distrae a los enemigos y detiene su desplazamiento.
        world_apolo = GameWorld()
        world_apolo.start("apolo")
        world_apolo.update(1 / 60, InputState(ability_pressed=True))
        for enemy in world_apolo.enemies:
            self.assertTrue(enemy.distracted)
            x_antes = enemy.rect.x
            world_apolo.update(1 / 60, InputState())
            self.assertEqual(enemy.rect.x, x_antes)

        # Luna otorga un escudo que bloquea el siguiente impacto sin perder vida.
        world_luna = GameWorld()
        world_luna.start("luna")
        salud_inicial = world_luna.player.health
        world_luna.update(1 / 60, InputState(ability_pressed=True))
        self.assertGreater(world_luna.player.shield_timer, 0.0)

        enemigo = world_luna.enemies[0]
        enemigo.rect.center = world_luna.player.rect.center
        world_luna.update(1 / 60, InputState())
        self.assertEqual(world_luna.player.health, salud_inicial)
        self.assertEqual(world_luna.player.shield_timer, 0.0)

    def test_08_ability_cooldown_of_twelve_seconds(self) -> None:
        world = GameWorld()
        world.start("apolo")
        assert world.companion is not None

        world.update(1 / 60, InputState(ability_pressed=True))
        self.assertAlmostEqual(
            world.companion.cooldown_remaining,
            ABILITY_COOLDOWN - (1 / 60),
            places=2,
        )
        self.assertFalse(world.companion.ready)

        # No puede reactivarse mientras sigue en enfriamiento.
        world.enemies[0].distracted_timer = 0.0
        world.update(1 / 60, InputState(ability_pressed=True))
        self.assertFalse(world.enemies[0].distracted)

        # Tras 12 segundos vuelve a estar disponible.
        for _ in range(125):
            world.update(0.1, InputState())
        self.assertTrue(world.companion.ready)
        self.assertEqual(world.companion.cooldown_remaining, 0.0)

        world.update(1 / 60, InputState(ability_pressed=True))
        self.assertTrue(world.enemies[0].distracted)

    def test_09_escape_returns_to_main_menu(self) -> None:
        manager = main.create_scene_manager(self.screen)
        manager.handle_event(key_down(pygame.K_SPACE))
        manager.update(1.0)
        manager.handle_event(key_down(pygame.K_RETURN))
        manager.update(1.0)
        self.assertIs(manager.current_scene, SceneName.GAME)

        # Inicia la partida y pulsa ESC para volver al menú.
        manager.handle_event(key_down(pygame.K_1))
        manager.handle_event(key_down(pygame.K_ESCAPE))
        manager.update(1.0)
        self.assertIs(manager.current_scene, SceneName.MAIN_MENU)

    def test_10_clean_shutdown(self) -> None:
        manager = main.create_scene_manager(self.screen)
        quit_event = pygame.event.Event(pygame.QUIT)
        self.assertFalse(manager.handle_event(quit_event))

        pygame.event.post(key_down(pygame.K_SPACE))
        pygame.event.post(pygame.event.Event(pygame.QUIT))
        main.run_game(self.screen)


if __name__ == "__main__":
    unittest.main(verbosity=2)
