"""Simulación del mundo jugable y sus reglas principales."""

from __future__ import annotations

import math
from enum import Enum, auto

import pygame

from entities.companion import Companion
from entities.enemy import Enemy
from entities.player import Player
from entities.projectile import Projectile
from systems.camera import Camera
from systems.input_state import InputState
from ui import theme
from world.level import Level

MAX_STEP = 1.0 / 60.0
MAX_STEPS = 240
PIT_MARGIN = 60
KNOCKBACK_X = 260.0
KNOCKBACK_Y = -240.0


class WorldState(Enum):
    """Estados de la partida."""

    SELECT = auto()
    PLAYING = auto()
    DEAD = auto()
    CLEARED = auto()


class GameWorld:
    """Nivel, jugadora, compañero, enemigos y proyectiles."""

    def __init__(self) -> None:
        self.level = Level()
        self.player = Player(*self.level.player_spawn)
        self.companion: Companion | None = None
        self.enemies: list[Enemy] = []
        self.projectiles: list[Projectile] = []
        self.camera = Camera(
            theme.WINDOW_SIZE,
            (self.level.width, self.level.height),
        )
        self.state = WorldState.SELECT
        self.selected_kind = "apolo"
        self.reset()

    @property
    def enemies_remaining(self) -> int:
        return sum(1 for enemy in self.enemies if enemy.alive)

    def reset(self) -> None:
        """Devuelve el mundo al estado de selección de compañero."""
        self.player.reset(*self.level.player_spawn)
        self.companion = None
        self.enemies = [
            Enemy(x, y, patrol) for x, y, patrol in self.level.enemy_specs
        ]
        self.projectiles = []
        self.state = WorldState.SELECT
        self.selected_kind = "apolo"
        self.camera.snap_to(self.player.rect)

    def start(self, kind: str) -> None:
        """Inicia la partida con el compañero elegido."""
        self.reset()
        self.selected_kind = kind
        x, y = self.level.companion_spawn
        self.companion = Companion(kind, x, y)
        self.state = WorldState.PLAYING
        self.camera.snap_to(self.player.rect)

    def restart(self) -> None:
        self.start(self.selected_kind)

    def update(self, dt: float, intent: InputState) -> None:
        if self.state is not WorldState.PLAYING or dt <= 0.0:
            return

        pasos = min(MAX_STEPS, max(1, math.ceil(dt / MAX_STEP)))
        sub_dt = dt / pasos
        for indice in range(pasos):
            self._step(sub_dt, intent, indice == 0)
            if self.state is not WorldState.PLAYING:
                break

        self.camera.update(dt, self.player.rect)

    def _step(self, dt: float, intent: InputState, first: bool) -> None:
        player = self.player
        solids = self.level.platforms
        bounds = self.level.bounds

        player.update(
            dt,
            intent.move_axis,
            intent.jump_pressed and first,
            solids,
            bounds,
        )

        if intent.shoot and player.try_shoot():
            mx, my = player.muzzle_position()
            self.projectiles.append(Projectile(mx, my, player.facing))

        if intent.ability_pressed and first and self.companion is not None:
            if self.companion.try_ability():
                self._apply_ability()

        if self.companion is not None:
            self.companion.update(dt, player, solids, bounds)

        for enemy in self.enemies:
            enemy.update(dt, solids, bounds)
        for projectile in self.projectiles:
            projectile.update(dt, solids, bounds)

        self._resolve_projectiles()
        if self.state is WorldState.PLAYING:
            self._resolve_contacts()
        if self.state is WorldState.PLAYING:
            self._handle_pits()

        self.enemies = [enemy for enemy in self.enemies if enemy.alive]
        self.projectiles = [
            projectile for projectile in self.projectiles if projectile.alive
        ]

        if self.state is WorldState.PLAYING and not self.enemies:
            self.state = WorldState.CLEARED

    def _apply_ability(self) -> None:
        assert self.companion is not None
        if self.companion.kind == "apolo":
            for enemy in self.enemies:
                enemy.distract(self.companion.profile.duration)
        else:
            self.player.add_shield(self.companion.profile.duration)

    def _resolve_projectiles(self) -> None:
        for projectile in self.projectiles:
            if not projectile.alive:
                continue
            for enemy in self.enemies:
                if enemy.alive and projectile.rect.colliderect(enemy.rect):
                    projectile.alive = False
                    enemy.take_hit(1)
                    break

    def _resolve_contacts(self) -> None:
        player = self.player
        for enemy in self.enemies:
            if not enemy.alive or not player.rect.colliderect(enemy.rect):
                continue

            resultado = player.take_damage(1)
            if resultado in ("hit", "shield"):
                direction = (
                    1 if player.rect.centerx >= enemy.rect.centerx else -1
                )
                player.velocity.x = direction * KNOCKBACK_X
                player.velocity.y = KNOCKBACK_Y
                player.on_ground = False

            if not player.alive:
                self.state = WorldState.DEAD
                return

    def _handle_pits(self) -> None:
        player = self.player
        limite = self.level.height + PIT_MARGIN

        if player.rect.top > limite:
            player.rect.topleft = self.level.player_spawn
            player.velocity.update(0.0, 0.0)
            player.health = max(0, player.health - 1)
            player.invulnerable_timer = max(
                player.invulnerable_timer, 1.0
            )
            self.camera.snap_to(player.rect)
            if not player.alive:
                self.state = WorldState.DEAD
                return

        if (
            self.companion is not None
            and self.companion.rect.top > limite
        ):
            self.companion.rect.midbottom = (
                player.rect.centerx - player.facing * 40,
                player.rect.bottom,
            )
            self.companion.velocity.update(0.0, 0.0)

        for enemy in self.enemies:
            if enemy.rect.top > limite:
                enemy.alive = False

    def draw(self, surface: pygame.Surface) -> None:
        self.level.draw_background(surface, self.camera)
        self.level.draw_platforms(surface, self.camera)

        for enemy in self.enemies:
            enemy.draw(surface, self.camera)
        if self.companion is not None:
            self.companion.draw(surface, self.camera)
        self.player.draw(surface, self.camera)
        for projectile in self.projectiles:
            projectile.draw(surface, self.camera)
