"""Simulación del mundo jugable: niveles, combate, progreso y reglas."""

from __future__ import annotations

import math
from enum import Enum, auto

import pygame

from entities.companion import Companion
from entities.enemy import Enemy
from entities.player import Player
from entities.projectile import EnemyProjectile, Projectile
from systems.audio import get_audio
from systems.camera import Camera
from systems.input_state import InputState
from systems.particles import ParticleSystem
from ui import theme
from world.level import Level
from world.level_loader import level_count

MAX_STEP = 1.0 / 60.0
MAX_STEPS = 240
PIT_MARGIN = 60
KNOCKBACK_X = 260.0
KNOCKBACK_Y = -240.0
LEVEL_BONUS = 250

COIN_GOLD = (255, 206, 74)
HIT_SPARK = (255, 236, 176)
ENEMY_DEATH = (196, 108, 232)


class WorldState(Enum):
    """Estados de la partida."""

    SELECT = auto()
    PLAYING = auto()
    CLEARED = auto()
    LEVEL_COMPLETE = auto()
    DEAD = auto()


class GameWorld:
    """Nivel, jugadora, compañero, enemigos, objetos y proyectiles."""

    def __init__(self, level_index: int = 0) -> None:
        self.level_index = max(0, min(level_count() - 1, level_index))
        self.level = Level(self.level_index)
        self.player = Player(*self.level.player_spawn)
        self.companion: Companion | None = None
        self.enemies: list[Enemy] = []
        self.projectiles: list[Projectile] = []
        self.enemy_projectiles: list[EnemyProjectile] = []
        self.particles = ParticleSystem()
        self.camera = Camera(
            theme.WINDOW_SIZE,
            (self.level.width, self.level.height),
        )
        self.state = WorldState.SELECT
        self.selected_kind = "apolo"

        self.score = 0
        self.coins = 0
        self.elapsed = 0.0
        self.collectibles: list[dict] = []
        self.checkpoints_activated: set[int] = set()
        self.respawn_point = self.level.player_spawn
        self.floating_texts: list[dict] = []
        self.banner_text = ""
        self.banner_timer = 0.0
        self.audio = get_audio()

        self.level_start_score = 0
        self.level_start_coins = 0
        self.level_start_elapsed = 0.0

        self._prepare_level()
        self.state = WorldState.SELECT

    # ------------------------------------------------------------------
    # Construcción y estados
    # ------------------------------------------------------------------
    def _prepare_level(self) -> None:
        self.enemies = [
            Enemy(x, y, patrol, kind)
            for x, y, patrol, kind in self.level.enemy_specs
        ]
        self.projectiles = []
        self.enemy_projectiles = []
        self.particles.clear()
        self.collectibles = []
        for item in self.level.collectible_specs:
            self.collectibles.append(
                {
                    "rect": pygame.Rect(item["x"] - 10, item["y"] - 10, 20, 20),
                    "kind": item["kind"],
                    "value": item["value"],
                    "phase": (item["x"] * 0.05) % math.tau,
                    "collected": False,
                }
            )
        self.checkpoints_activated = set()
        self.respawn_point = self.level.player_spawn
        self.floating_texts = []
        self.banner_text = f"NIVEL {self.level.id} · {self.level.name.upper()}"
        self.banner_timer = 3.2
        self.camera.snap_to(self.player.rect)
        self.level_start_score = self.score
        self.level_start_coins = self.coins
        self.level_start_elapsed = self.elapsed

    @property
    def enemies_remaining(self) -> int:
        return sum(1 for enemy in self.enemies if enemy.alive)

    @property
    def all_levels_done(self) -> bool:
        return self.level_index >= level_count() - 1

    def reset(self) -> None:
        """Devuelve el mundo al estado de selección de compañero."""
        self.level = Level(self.level_index)
        self.player.reset(*self.level.player_spawn)
        self.companion = None
        self.score = 0
        self.coins = 0
        self.elapsed = 0.0
        self._prepare_level()
        self.state = WorldState.SELECT
        self.selected_kind = "apolo"

    def start(self, kind: str) -> None:
        """Inicia la partida en el nivel actual con el compañero elegido."""
        self.player.reset(*self.level.player_spawn)
        self._prepare_level()
        self.selected_kind = kind
        x, y = self.level.companion_spawn
        self.companion = Companion(kind, x, y)
        self.state = WorldState.PLAYING
        self.camera.snap_to(self.player.rect)

    def restart(self) -> None:
        """Reinicia el nivel actual sin conservar el botín del intento fallido."""
        self.score = self.level_start_score
        self.coins = self.level_start_coins
        self.elapsed = self.level_start_elapsed
        self.start(self.selected_kind)

    def load_level(self, index: int, keep_stats: bool = True) -> None:
        """Carga otro nivel conservando salud, puntaje y compañero."""
        health = self.player.health
        self.level_index = max(0, min(level_count() - 1, index))
        self.level = Level(self.level_index)
        self.player.reset(*self.level.player_spawn)
        if keep_stats:
            self.player.health = max(1, health)
        self._prepare_level()
        if self.companion is not None:
            x, y = self.level.companion_spawn
            self.companion.reset(x, y)
        self.state = WorldState.PLAYING
        self.camera.snap_to(self.player.rect)

    def next_level(self) -> bool:
        """Avanza al siguiente nivel; devuelve False si la campaña terminó."""
        if self.level_index >= level_count() - 1:
            return False
        self.load_level(self.level_index + 1, keep_stats=True)
        return True

    # ------------------------------------------------------------------
    # Ciclo de simulación
    # ------------------------------------------------------------------
    def update(self, dt: float, intent: InputState) -> None:
        if self.state not in (WorldState.PLAYING, WorldState.CLEARED):
            return
        if dt <= 0.0:
            return

        self.elapsed += dt
        self.banner_timer = max(0.0, self.banner_timer - dt)
        self.particles.update(dt)
        for text in self.floating_texts:
            text["timer"] -= dt
            text["y"] -= 34.0 * dt
        self.floating_texts = [t for t in self.floating_texts if t["timer"] > 0]

        for moving in self.level.moving_platforms:
            moving.update(dt)
            if self.player.rect.bottom in (
                moving.rect.top + 1,
                moving.rect.top,
                moving.rect.top - 1,
            ) and moving.rect.left - 4 <= self.player.rect.centerx <= moving.rect.right + 4:
                self.player.rect.x += int(round(moving.delta.x))
                self.player.rect.y += int(round(moving.delta.y))

        pasos = min(MAX_STEPS, max(1, math.ceil(dt / MAX_STEP)))
        sub_dt = dt / pasos
        for indice in range(pasos):
            self._step(sub_dt, intent, indice == 0)
            if self.state not in (WorldState.PLAYING, WorldState.CLEARED):
                break

        self.camera.update(dt, self.player.rect)

    def _step(self, dt: float, intent: InputState, first: bool) -> None:
        player = self.player
        solids = self._solids()
        bounds = self.level.bounds

        player.update(
            dt,
            intent.move_axis,
            intent.jump_pressed and first,
            solids,
            bounds,
        )
        if intent.jump_pressed and first and player.velocity.y < 0.0:
            self.audio.play("jump")

        if intent.shoot and player.try_shoot():
            mx, my = player.muzzle_position()
            self.projectiles.append(Projectile(mx, my, player.facing))
            self.audio.play("shoot")

        if intent.ability_pressed and first and self.companion is not None:
            if self.companion.try_ability():
                self._apply_ability()
                self.audio.play("ability")

        if self.companion is not None:
            self.companion.update(dt, player, solids, bounds)

        for enemy in self.enemies:
            enemy.update(dt, solids, bounds, player)
            if enemy.shot_requested:
                ex, ey = enemy.muzzle_position()
                self.enemy_projectiles.append(
                    EnemyProjectile(ex, ey, player.rect.center)
                )

        for projectile in self.projectiles:
            projectile.update(dt, solids, bounds)
        for projectile in self.enemy_projectiles:
            projectile.update(dt, solids, bounds)

        self._resolve_projectiles()
        if self.state in (WorldState.PLAYING, WorldState.CLEARED):
            self._resolve_hazards()
        if self.state in (WorldState.PLAYING, WorldState.CLEARED):
            self._resolve_contacts()
        if self.state in (WorldState.PLAYING, WorldState.CLEARED):
            self._resolve_collectibles()
            self._resolve_checkpoints()
            self._resolve_goal()
        if self.state in (WorldState.PLAYING, WorldState.CLEARED):
            self._handle_pits()

        self.enemies = [enemy for enemy in self.enemies if enemy.alive]
        self.projectiles = [
            projectile for projectile in self.projectiles if projectile.alive
        ]
        self.enemy_projectiles = [
            projectile for projectile in self.enemy_projectiles if projectile.alive
        ]

        if (
            self.state is WorldState.PLAYING
            and not self.enemies
            and self.enemies_remaining == 0
        ):
            self.state = WorldState.CLEARED
            self.banner_text = "ZONA DESPEJADA · AVANZA AL PORTAL"
            self.banner_timer = 3.0

    def _solids(self) -> list[pygame.Rect]:
        solids = list(self.level.platforms)
        solids.extend(moving.rect for moving in self.level.moving_platforms)
        return solids

    # ------------------------------------------------------------------
    # Reglas
    # ------------------------------------------------------------------
    def _apply_ability(self) -> None:
        assert self.companion is not None
        cx = self.companion.rect.centerx
        cy = self.companion.rect.centery
        if self.companion.kind == "apolo":
            for enemy in self.enemies:
                enemy.distract(self.companion.profile.duration)
            if self.companion.profile.duration:
                self.particles.burst(cx, cy, (255, 214, 120), count=14, speed=220)
        else:
            self.player.add_shield(self.companion.profile.duration)
            self.particles.burst(
                self.player.rect.centerx,
                self.player.rect.centery,
                (126, 214, 255),
                count=16,
                speed=200,
            )

    def _resolve_projectiles(self) -> None:
        for projectile in self.projectiles:
            if not projectile.alive:
                continue
            for enemy in self.enemies:
                if enemy.alive and projectile.rect.colliderect(enemy.rect):
                    projectile.alive = False
                    self.particles.burst(
                        projectile.rect.centerx,
                        projectile.rect.centery,
                        HIT_SPARK,
                        count=6,
                        speed=150,
                    )
                    if enemy.take_hit(1):
                        self.score += enemy.score_value
                        self.particles.burst(
                            enemy.rect.centerx,
                            enemy.rect.centery,
                            ENEMY_DEATH,
                            count=18,
                            speed=230,
                        )
                        self._float_text(
                            f"+{enemy.score_value}",
                            enemy.rect.centerx,
                            enemy.rect.y - 6,
                            (255, 232, 132),
                        )
                        self.audio.play("hit")
                    break

        for projectile in self.enemy_projectiles:
            if not projectile.alive:
                continue
            if projectile.rect.colliderect(self.player.rect):
                projectile.alive = False
                resultado = self.player.take_damage(1)
                if resultado in ("hit", "shield"):
                    self._knockback(projectile.rect.centerx)
                    self.particles.burst(
                        projectile.rect.centerx,
                        projectile.rect.centery,
                        (232, 148, 255),
                        count=8,
                        speed=170,
                    )
                if not self.player.alive:
                    self.state = WorldState.DEAD

    def _resolve_hazards(self) -> None:
        for hazard in self.level.hazard_rects:
            if not self.player.rect.colliderect(hazard):
                continue
            resultado = self.player.take_damage(1)
            if resultado in ("hit", "shield"):
                self.player.velocity.y = -430.0
                self.player.on_ground = False
                self.audio.play("hit")
                self.particles.burst(
                    hazard.centerx,
                    hazard.top,
                    (226, 230, 240),
                    count=8,
                    speed=160,
                )
            if not self.player.alive:
                self.state = WorldState.DEAD
                return

    def _resolve_contacts(self) -> None:
        player = self.player
        for enemy in self.enemies:
            if not enemy.alive or not player.rect.colliderect(enemy.rect):
                continue
            resultado = player.take_damage(enemy.contact_damage)
            if resultado in ("hit", "shield"):
                self._knockback(enemy.rect.centerx)
                self.audio.play("hit")
            if not player.alive:
                self.state = WorldState.DEAD
                return

    def _knockback(self, source_x: float) -> None:
        direction = 1 if self.player.rect.centerx >= source_x else -1
        self.player.velocity.x = direction * KNOCKBACK_X
        self.player.velocity.y = KNOCKBACK_Y
        self.player.on_ground = False

    def _resolve_collectibles(self) -> None:
        for item in self.collectibles:
            if item["collected"]:
                continue
            if not self.player.rect.colliderect(item["rect"]):
                continue
            item["collected"] = True
            kind = item["kind"]
            if kind == "medkit":
                self.player.heal(1)
                self._float_text("+1 VIDA", item["rect"].centerx, item["rect"].y, (138, 224, 150))
                self.particles.burst(
                    item["rect"].centerx, item["rect"].centery, (124, 224, 138), count=12
                )
            elif kind == "rapid":
                self.player.activate_rapid()
                self._float_text("DISPARO RÁPIDO", item["rect"].centerx, item["rect"].y, (132, 220, 255))
                self.particles.burst(
                    item["rect"].centerx, item["rect"].centery, (132, 220, 255), count=12
                )
            else:
                self.coins += 1
                self.score += item["value"]
                self._float_text(
                    f"+{item['value']}",
                    item["rect"].centerx,
                    item["rect"].y,
                    COIN_GOLD,
                )
                self.particles.burst(
                    item["rect"].centerx, item["rect"].centery, COIN_GOLD, count=9
                )
            self.audio.play("pickup")

    def _resolve_checkpoints(self) -> None:
        for index, (x, y) in enumerate(self.level.checkpoint_positions):
            if index in self.checkpoints_activated:
                continue
            rect = pygame.Rect(x - 8, y - 8, 30, 60)
            if self.player.rect.colliderect(rect):
                self.checkpoints_activated.add(index)
                self.respawn_point = (x, y)
                self.player.heal(1)
                self._float_text("PUNTO DE CONTROL", x, y - 10, (255, 224, 140))
                self.particles.burst(x, y, (255, 214, 120), count=12)
                self.audio.play("pickup")

    def _resolve_goal(self) -> None:
        if not self.player.rect.colliderect(self.level.goal_rect):
            return
        bonus = 0
        if not self.enemies:
            bonus = LEVEL_BONUS
        self.score += bonus
        self.state = WorldState.LEVEL_COMPLETE
        self.audio.play("clear")
        self.particles.burst(
            self.level.goal_rect.centerx,
            self.level.goal_rect.centery,
            (140, 240, 220),
            count=26,
            speed=260,
        )

    def _handle_pits(self) -> None:
        player = self.player
        limite = self.level.height + PIT_MARGIN

        if player.rect.top > limite:
            player.rect.topleft = self.respawn_point
            player.velocity.update(0.0, 0.0)
            player.health = max(0, player.health - 1)
            player.invulnerable_timer = max(player.invulnerable_timer, 1.0)
            self.camera.snap_to(player.rect)
            self.audio.play("hit")
            if not player.alive:
                self.state = WorldState.DEAD
                return

        if self.companion is not None and self.companion.rect.top > limite:
            self.companion.rect.midbottom = (
                player.rect.centerx - player.facing * 40,
                player.rect.bottom,
            )
            self.companion.velocity.update(0.0, 0.0)

        for enemy in self.enemies:
            if enemy.rect.top > limite:
                enemy.alive = False

    def _float_text(
        self,
        text: str,
        x: float,
        y: float,
        color: tuple[int, int, int],
    ) -> None:
        self.floating_texts.append(
            {
                "text": text,
                "x": float(x),
                "y": float(y),
                "color": color,
                "timer": 0.9,
                "max": 0.9,
            }
        )

    # ------------------------------------------------------------------
    # Dibujo
    # ------------------------------------------------------------------
    def draw(self, surface: pygame.Surface) -> None:
        self.level.draw_background(surface, self.camera)
        self.level.draw_platforms(surface, self.camera)
        self.level.draw_goal(surface, self.camera, self.elapsed)
        self.level.draw_checkpoints(
            surface, self.camera, self.checkpoints_activated, self.elapsed
        )
        self._draw_collectibles(surface)

        for enemy in self.enemies:
            enemy.draw(surface, self.camera)
        for projectile in self.enemy_projectiles:
            projectile.draw(surface, self.camera)
        if self.companion is not None:
            self.companion.draw(surface, self.camera)
        self.player.draw(surface, self.camera)
        for projectile in self.projectiles:
            projectile.draw(surface, self.camera)
        self.particles.draw(surface, self.camera)

        self.level.draw_foreground(surface, self.camera)
        self.level.draw_ambient(surface, self.camera, self.elapsed)
        self._draw_float_texts(surface)

    def _draw_collectibles(self, surface: pygame.Surface) -> None:
        font = pygame.font.Font(None, 16)
        for item in self.collectibles:
            if item["collected"]:
                continue
            rect = self.camera.apply(item["rect"])
            if not self.camera.visible(item["rect"], margin=40):
                continue
            t = self.elapsed * 4.0 + item["phase"]
            bob = int(math.sin(t) * 4)
            cx = rect.centerx
            cy = rect.centery + bob
            if item["kind"] == "coin":
                width = max(4, int(abs(math.cos(t)) * 10))
                pygame.draw.ellipse(
                    surface, (198, 138, 26), (cx - width, cy - 10, width * 2, 20)
                )
                pygame.draw.ellipse(
                    surface, COIN_GOLD, (cx - width + 2, cy - 8, max(2, width * 2 - 4), 16)
                )
                if width > 4:
                    pygame.draw.circle(surface, (255, 248, 200), (cx, cy), 3)
            elif item["kind"] == "medkit":
                pygame.draw.rect(
                    surface, (238, 244, 240), (cx - 11, cy - 9, 22, 18), border_radius=4
                )
                pygame.draw.rect(
                    surface, (198, 44, 52), (cx - 3, cy - 7, 6, 14), border_radius=2
                )
                pygame.draw.rect(
                    surface, (198, 44, 52), (cx - 8, cy - 2, 16, 6), border_radius=2
                )
            else:
                pygame.draw.circle(surface, (36, 108, 168), (cx, cy), 10)
                pygame.draw.circle(surface, (132, 220, 255), (cx, cy), 8)
                pygame.draw.polygon(
                    surface,
                    (255, 252, 214),
                    [(cx - 2, cy - 6), (cx + 3, cy - 1), (cx, cy - 1), (cx + 2, cy + 6), (cx - 4, cy), (cx - 1, cy)],
                )
            pygame.draw.circle(surface, (255, 255, 255, 60), (cx, cy), 14, 1)

    def _draw_float_texts(self, surface: pygame.Surface) -> None:
        font = pygame.font.Font(None, 20)
        for text in self.floating_texts:
            alpha = max(0.0, min(1.0, text["timer"] / text["max"]))
            imagen = font.render(text["text"], True, text["color"])
            imagen.set_alpha(int(255 * alpha))
            surface.blit(
                imagen,
                imagen.get_rect(
                    center=(int(text["x"]) - self.camera.x, int(text["y"]))
                ),
            )
