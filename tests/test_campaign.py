"""Pruebas de campaña, niveles, puntajes y algoritmos de rasterización."""

from __future__ import annotations

import json
import os
import sys
import tempfile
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
from scenes.level_select_scene import LevelSelectScene  # noqa: E402
from scenes.scene import SESSION, SceneAction, SceneName  # noqa: E402
from systems import graphics  # noqa: E402
from systems.input_state import InputState  # noqa: E402
from systems.physics import move_body  # noqa: E402
from systems.score_storage import MAX_RECORDS, load_scores, save_score  # noqa: E402
from world.game_world import GameWorld, WorldState  # noqa: E402
from world.level_loader import level_count, level_metadata, load_level_data  # noqa: E402


class CampaignDataTests(unittest.TestCase):
    """Niveles JSON, persistencia y campaña."""

    @classmethod
    def setUpClass(cls) -> None:
        pygame.init()
        pygame.display.set_mode((800, 450))

    @classmethod
    def tearDownClass(cls) -> None:
        pygame.quit()

    def setUp(self) -> None:
        SESSION.start_level = 0

    def test_levels_are_complete_and_loaded_from_json(self) -> None:
        self.assertEqual(level_count(), 4)
        names = [meta["name"] for meta in level_metadata()]
        self.assertEqual(names[0], "Costa Pacífica")
        self.assertEqual(names[3], "Desierto de La Tatacoa")

        for index in range(level_count()):
            data = load_level_data(index)
            self.assertTrue(data["_source"].endswith(".json"))
            self.assertGreaterEqual(len(data["platforms"]), 8)
            self.assertGreaterEqual(len(data["enemies"]), 5)
            self.assertGreaterEqual(len(data["collectibles"]), 5)
            self.assertEqual(len(data["goal_rect"]), 4)
            for x, y, width, height in data["platforms"]:
                self.assertGreater(width, 0)
                self.assertGreater(height, 0)
            for enemy in data["enemies"]:
                self.assertIn(
                    enemy["kind"], ("stalker", "guard", "spitter", "colossus")
                )

    def test_score_storage_persists_and_sorts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "scores.json"
            self.assertEqual(load_scores(path), [])

            save_score(100, 80.0, 1, "apolo", "DERROTA", path=path)
            save_score(900, 120.0, 4, "luna", "CAMPAÑA COMPLETADA", path=path)
            save_score(900, 60.0, 4, "apolo", "CAMPAÑA COMPLETADA", path=path)

            records = load_scores(path)
            self.assertEqual([r.score for r in records], [900, 900, 100])
            self.assertEqual(records[0].time_seconds, 60.0)
            self.assertEqual(records[0].companion, "APOLO")

            for i in range(MAX_RECORDS + 4):
                save_score(i, 10.0 + i, 1, "luna", "DERROTA", path=path)
            self.assertEqual(len(load_scores(path)), MAX_RECORDS)

            raw = json.loads(path.read_text(encoding="utf-8"))
            self.assertIn("records", raw)
            self.assertEqual(len(raw["records"]), MAX_RECORDS)

    def test_corrupted_score_file_is_ignored(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "scores.json"
            path.write_text("{ esto no es json", encoding="utf-8")
            self.assertEqual(load_scores(path), [])

    def test_campaign_advances_and_preserves_stats(self) -> None:
        world = GameWorld(0)
        world.start("apolo")
        world.score = 340
        world.player.health = 3

        self.assertTrue(world.next_level())
        self.assertEqual(world.level_index, 1)
        self.assertEqual(world.state, WorldState.PLAYING)
        self.assertEqual(world.score, 340)
        self.assertEqual(world.player.health, 3)

        final = GameWorld(level_count() - 1)
        final.start("luna")
        self.assertFalse(final.next_level())
        self.assertTrue(final.all_levels_done)

    def test_restart_discards_run_loot_but_keeps_level_baseline(self) -> None:
        world = GameWorld(0)
        world.start("apolo")
        baseline = world.score
        world.score += 500
        world.coins += 4
        world.restart()
        self.assertEqual(world.score, baseline)
        self.assertEqual(world.coins, 0)
        self.assertEqual(world.state, WorldState.PLAYING)

    def test_level_select_sets_session_level(self) -> None:
        scene = LevelSelectScene()
        scene.on_enter()
        command = scene.handle_event(
            pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT)
        )
        self.assertIsNone(command)
        self.assertEqual(scene._index, 1)

        command = scene.handle_event(
            pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)
        )
        self.assertIsNotNone(command)
        self.assertIs(command.action, SceneAction.CHANGE)
        self.assertIs(command.target, SceneName.GAME)
        self.assertEqual(SESSION.start_level, 1)

    def test_death_saves_a_score_once(self) -> None:
        scene = GameScene()
        scene.on_enter()
        scene._start("apolo")
        scene._world.score = 450
        scene._world.state = WorldState.DEAD

        with patch("scenes.game_scene.save_score") as mocked:
            scene.update(0.0, InputState())
            scene.update(0.0, InputState())
        mocked.assert_called_once()
        self.assertTrue(scene._score_saved)
        self.assertEqual(SESSION.last_score, 450)
        self.assertEqual(SESSION.last_outcome, "DERROTA")

    def test_final_level_completes_campaign_and_saves(self) -> None:
        scene = GameScene()
        scene.on_enter()
        scene._world = GameWorld(level_count() - 1)
        scene._start("luna")
        scene._world.score = 1234
        scene._world.state = WorldState.LEVEL_COMPLETE

        with patch("scenes.game_scene.save_score") as mocked:
            scene._advance_level()

        self.assertTrue(scene._campaign_complete)
        mocked.assert_called_once_with(
            score=1234,
            time_seconds=scene._world.elapsed,
            level_reached=4,
            companion="luna",
            outcome="CAMPAÑA COMPLETADA",
        )


class RasterizationTests(unittest.TestCase):
    """Verifica los algoritmos manuales exigidos por la rúbrica IS623."""

    def test_bresenham_line_endpoints_and_continuity(self) -> None:
        points = graphics.bresenham_line_points(2, 3, 17, 11)
        self.assertEqual(points[0], (2, 3))
        self.assertEqual(points[-1], (17, 11))
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            self.assertLessEqual(abs(x1 - x0), 1)
            self.assertLessEqual(abs(y1 - y0), 1)

        reverse = graphics.bresenham_line_points(17, 11, 2, 3)
        self.assertEqual(reverse[0], (17, 11))
        self.assertEqual(reverse[-1], (2, 3))
        self.assertEqual(len(points), len(reverse))

    def test_midpoint_circle_is_symmetric(self) -> None:
        points = graphics.midpoint_circle_points(20, 20, 9)
        self.assertIn((29, 20), points)
        self.assertIn((11, 20), points)
        self.assertIn((20, 29), points)
        for x, y in points:
            self.assertIn((40 - x, y), points)
            self.assertIn((x, 40 - y), points)
            self.assertIn((40 - x, 40 - y), points)

    def test_bezier_curves_hit_control_endpoints(self) -> None:
        quadratic = graphics.quadratic_bezier((0, 0), (10, 20), (30, 0), steps=8)
        self.assertEqual(quadratic[0], (0, 0))
        self.assertEqual(quadratic[-1], (30, 0))
        self.assertEqual(quadratic[len(quadratic) // 2], (12, 10))

        cubic = graphics.cubic_bezier(
            (0, 0), (10, 30), (20, 30), (30, 0), steps=12
        )
        self.assertEqual(cubic[0], (0, 0))
        self.assertEqual(cubic[-1], (30, 0))

    def test_affine_transform_scales_rotates_and_translates(self) -> None:
        square = [(0.0, 0.0), (10.0, 0.0), (10.0, 10.0), (0.0, 10.0)]
        scaled = graphics.transform_polygon_2d(
            square, scale=2.0, translation=(5.0, 5.0)
        )
        self.assertEqual(scaled, [(5, 5), (25, 5), (25, 25), (5, 25)])

        rotated = graphics.transform_polygon_2d([(10.0, 0.0)], angle_rad=1.5707963)
        self.assertEqual(rotated[0], (0, 10))


class PhysicsRegressionTests(unittest.TestCase):
    """Regresión: varias colisiones en el mismo eje no teletransportan el cuerpo."""

    @classmethod
    def setUpClass(cls) -> None:
        pygame.init()

    @classmethod
    def tearDownClass(cls) -> None:
        pygame.quit()

    def test_falling_body_stays_on_top_of_overlapping_solids(self) -> None:
        class Body:
            def __init__(self) -> None:
                self.rect = pygame.Rect(10, 20, 16, 20)
                self.velocity = pygame.Vector2(0.0, 200.0)

        body = Body()
        solids = [
            pygame.Rect(0, 40, 200, 20),
            pygame.Rect(8, 0, 24, 40),  # columna apoyada sobre el suelo
        ]
        on_ground, _ = move_body(body, 1.0 / 60.0, solids)
        self.assertTrue(on_ground)
        # El cuerpo nunca debe quedar por debajo del sólido superior.
        self.assertLessEqual(body.rect.bottom, 40)
        self.assertEqual(body.velocity.y, 0.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
