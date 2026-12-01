"""Enemigo básico de patrulla para el prototipo."""

from __future__ import annotations

import pygame

from systems.physics import apply_gravity, move_body

WIDTH = 34
HEIGHT = 30
MAX_HEALTH = 2
SPEED = 58.0
HIT_FLASH_TIME = 0.12

BODY = (92, 58, 62)
BELLY = (126, 84, 84)
DARK = (58, 34, 40)
EYE = (255, 92, 74)


class Enemy:
    """Criatura que patrulla una plataforma y daña al contacto."""

    def __init__(self, x: float, y: float, patrol: int = 70) -> None:
        self.rect = pygame.Rect(round(x), round(y), WIDTH, HEIGHT)
        self.velocity = pygame.Vector2(0.0, 0.0)
        self.spawn_x = self.rect.centerx
        self.patrol = patrol
        self.facing = 1
        self.health = MAX_HEALTH
        self.alive = True
        self.on_ground = False
        self.hit_flash = 0.0
        self.distracted_timer = 0.0
        self.anim_time = 0.0

    @property
    def distracted(self) -> bool:
        return self.distracted_timer > 0.0

    def update(
        self,
        dt: float,
        solids: list[pygame.Rect],
        bounds: pygame.Rect,
    ) -> None:
        if not self.alive:
            return

        self.anim_time += dt
        self.hit_flash = max(0.0, self.hit_flash - dt)
        self.distracted_timer = max(0.0, self.distracted_timer - dt)

        if self.distracted_timer <= 0.0:
            if self.on_ground:
                ahead_x = (
                    self.rect.centerx
                    + self.facing * (self.rect.width // 2 + 4)
                )
                probe = pygame.Rect(ahead_x, self.rect.bottom + 2, 4, 10)
                if not any(probe.colliderect(s) for s in solids):
                    self.facing *= -1

            if self.rect.centerx > self.spawn_x + self.patrol:
                self.facing = -1
            elif self.rect.centerx < self.spawn_x - self.patrol:
                self.facing = 1

        if self.distracted_timer > 0.0:
            self.velocity.x = 0.0
        else:
            self.velocity.x = self.facing * SPEED

        apply_gravity(self, dt)
        on_ground, hit_wall = move_body(self, dt, solids)
        self.on_ground = on_ground
        if hit_wall:
            self.facing *= -1

        self.rect.x = max(bounds.left, min(bounds.right - self.rect.width,
                                           self.rect.x))

    def take_hit(self, amount: int = 1) -> bool:
        """Aplica daño y devuelve True si el enemigo ha caído."""
        if not self.alive:
            return False
        self.health -= amount
        self.hit_flash = HIT_FLASH_TIME
        if self.health <= 0:
            self.health = 0
            self.alive = False
            return True
        return False

    def distract(self, seconds: float) -> None:
        self.distracted_timer = max(self.distracted_timer, seconds)

    def draw(self, surface: pygame.Surface, camera: object) -> None:
        rect = camera.apply(self.rect)  # type: ignore[attr-defined]
        if not camera.visible(self.rect):  # type: ignore[attr-defined]
            return

        pygame.draw.ellipse(
            surface,
            (28, 30, 24),
            (rect.centerx - 16, rect.bottom - 5, 32, 7),
        )

        body_color = (236, 236, 232) if self.hit_flash > 0.0 else BODY
        x, y = rect.topleft
        facing = self.facing

        pygame.draw.ellipse(surface, body_color, (x, y + 10, 34, 18))
        pygame.draw.ellipse(surface, BELLY, (x + 6, y + 16, 20, 10))

        head_x = rect.centerx + facing * 12
        pygame.draw.circle(surface, body_color, (head_x, y + 12), 10)
        pygame.draw.polygon(
            surface,
            DARK,
            [
                (head_x - 8, y + 6),
                (head_x - 4, y - 4),
                (head_x, y + 6),
            ],
        )
        pygame.draw.polygon(
            surface,
            DARK,
            [
                (head_x + 2, y + 6),
                (head_x + 7, y - 3),
                (head_x + 9, y + 7),
            ],
        )
        pygame.draw.circle(
            surface, EYE, (head_x + facing * 4, y + 11), 2
        )

        cola_x = x if facing > 0 else x + 34
        pygame.draw.line(
            surface,
            DARK,
            (cola_x, y + 14),
            (cola_x - facing * 10, y + 6),
            3,
        )

        pygame.draw.rect(surface, DARK, (x + 5, y + 24, 6, 7))
        pygame.draw.rect(surface, DARK, (x + 23, y + 24, 6, 7))

        if self.distracted:
            marca_x = rect.centerx
            marca_y = rect.y - 10
            pygame.draw.rect(
                surface, (255, 214, 90), (marca_x - 2, marca_y, 4, 9)
            )
            pygame.draw.circle(
                surface, (255, 214, 90), (marca_x, marca_y + 13), 2
            )
