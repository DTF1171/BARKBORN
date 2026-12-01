"""Dahiana Ramírez: protagonista controlable."""

from __future__ import annotations

import pygame

from systems.physics import (
    apply_gravity,
    clamp_axis,
    move_body,
    move_toward,
)

WIDTH = 26
HEIGHT = 46
MOVE_SPEED = 230.0
ACCELERATION = 2600.0
FRICTION = 3200.0
JUMP_SPEED = 680.0
SHOOT_COOLDOWN = 0.22
MAX_HEALTH = 5
INVULNERABLE_TIME = 1.1
SHIELD_BLOCK_TIME = 0.6
MUZZLE_TIME = 0.07

SKIN = (214, 166, 122)
HAIR = (48, 34, 28)
SHIRT = (236, 228, 208)
PANTS = (74, 86, 58)
BOOTS = (62, 44, 32)
BACKPACK = (122, 86, 52)
GUN = (54, 56, 64)


class Player:
    """Personaje con movimiento, salto, disparo y salud."""

    def __init__(self, x: float, y: float) -> None:
        self.rect = pygame.Rect(0, 0, WIDTH, HEIGHT)
        self.velocity = pygame.Vector2(0.0, 0.0)
        self.reset(x, y)

    def reset(self, x: float, y: float) -> None:
        self.rect.topleft = (round(x), round(y))
        self.velocity.update(0.0, 0.0)
        self.facing = 1
        self.on_ground = False
        self.health = MAX_HEALTH
        self.invulnerable_timer = 0.0
        self.shield_timer = 0.0
        self.shoot_timer = 0.0
        self.muzzle_timer = 0.0
        self.anim_time = 0.0

    @property
    def alive(self) -> bool:
        return self.health > 0

    @property
    def center(self) -> tuple[int, int]:
        return self.rect.center

    def update(
        self,
        dt: float,
        move_axis: float,
        jump_pressed: bool,
        solids: list[pygame.Rect],
        bounds: pygame.Rect,
    ) -> None:
        self.anim_time += dt
        self.shoot_timer = max(0.0, self.shoot_timer - dt)
        self.muzzle_timer = max(0.0, self.muzzle_timer - dt)
        self.invulnerable_timer = max(0.0, self.invulnerable_timer - dt)
        self.shield_timer = max(0.0, self.shield_timer - dt)

        axis = max(-1.0, min(1.0, move_axis))
        target_speed = axis * MOVE_SPEED
        if axis != 0.0:
            self.velocity.x = move_toward(
                self.velocity.x, target_speed, ACCELERATION * dt
            )
            self.facing = 1 if axis > 0 else -1
        else:
            self.velocity.x = move_toward(
                self.velocity.x, 0.0, FRICTION * dt
            )

        if jump_pressed and self.on_ground:
            self.velocity.y = -JUMP_SPEED
            self.on_ground = False

        apply_gravity(self, dt)
        on_ground, _ = move_body(self, dt, solids)
        self.on_ground = on_ground
        clamp_axis(self.rect, bounds)

    def try_shoot(self) -> bool:
        """Inicia un disparo si la cadencia lo permite."""
        if self.shoot_timer > 0.0:
            return False
        self.shoot_timer = SHOOT_COOLDOWN
        self.muzzle_timer = MUZZLE_TIME
        return True

    def muzzle_position(self) -> tuple[int, int]:
        return (
            self.rect.centerx + self.facing * 16,
            self.rect.centery - 4,
        )

    def add_shield(self, seconds: float) -> None:
        self.shield_timer = max(self.shield_timer, seconds)

    def take_damage(self, amount: int = 1) -> str:
        """Aplica daño. Devuelve ``hit``, ``shield`` o ``none``."""
        if amount <= 0 or self.invulnerable_timer > 0.0:
            return "none"
        if self.shield_timer > 0.0:
            self.shield_timer = 0.0
            self.invulnerable_timer = SHIELD_BLOCK_TIME
            return "shield"
        self.health = max(0, self.health - amount)
        self.invulnerable_timer = INVULNERABLE_TIME
        return "hit"

    def draw(self, surface: pygame.Surface, camera: object) -> None:
        rect = camera.apply(self.rect)  # type: ignore[attr-defined]
        blink = (
            self.invulnerable_timer > 0.0
            and self.shield_timer <= 0.0
            and int(self.invulnerable_timer * 20) % 2 == 0
        )

        pygame.draw.ellipse(
            surface,
            (28, 32, 26),
            (rect.centerx - 13, rect.bottom - 5, 26, 7),
        )

        if blink:
            return

        x, y = rect.topleft
        cx = rect.centerx
        facing = self.facing

        swing = 0
        if self.on_ground and abs(self.velocity.x) > 20:
            swing = 2 if int(self.anim_time * 10) % 2 == 0 else -2

        # Mochila detrás del torso.
        pygame.draw.rect(
            surface,
            BACKPACK,
            (cx - facing * 12 - 4, y + 17, 9, 15),
            border_radius=2,
        )

        # Piernas y botas.
        pygame.draw.rect(surface, PANTS, (x + 5, y + 31 + swing, 7, 12))
        pygame.draw.rect(surface, PANTS, (x + 14, y + 31 - swing, 7, 12))
        pygame.draw.rect(surface, BOOTS, (x + 4, y + 41 + swing, 8, 5))
        pygame.draw.rect(surface, BOOTS, (x + 13, y + 41 - swing, 8, 5))

        # Torso.
        pygame.draw.rect(
            surface, SHIRT, (x + 4, y + 16, 18, 17), border_radius=2
        )
        pygame.draw.rect(surface, (186, 178, 158), (x + 4, y + 29, 18, 3))

        # Cabello y cabeza.
        pygame.draw.circle(surface, HAIR, (cx - facing, y + 9), 8)
        pygame.draw.rect(
            surface, HAIR, (cx - facing * 7 - 2, y + 9, 5, 14)
        )
        pygame.draw.circle(surface, SKIN, (cx + facing * 2, y + 9), 7)
        pygame.draw.circle(
            surface, (36, 28, 24), (cx + facing * 4, y + 8), 1
        )

        # Brazo y arma apuntando hacia la dirección de disparo.
        hand_x = cx + facing * 13
        pygame.draw.line(
            surface, SKIN, (cx, y + 22), (hand_x, y + 24), 3
        )
        if facing > 0:
            pygame.draw.rect(surface, GUN, (cx + 8, y + 21, 11, 4))
        else:
            pygame.draw.rect(surface, GUN, (cx - 19, y + 21, 11, 4))

        if self.muzzle_timer > 0.0:
            pygame.draw.circle(
                surface, (255, 226, 132), (hand_x, y + 23), 5
            )

        if self.shield_timer > 0.0:
            radio = 24 + int(2 * (self.shield_timer % 0.5) * 4)
            pygame.draw.circle(
                surface, (126, 214, 255), rect.center, radio, 2
            )
