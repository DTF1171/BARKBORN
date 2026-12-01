"""Proyectiles de energía disparados por Dahiana."""

from __future__ import annotations

import pygame

WIDTH = 12
HEIGHT = 6
SPEED = 640.0
LIFETIME = 1.5


class Projectile:
    """Bala horizontal con vida limitada y colisión contra sólidos."""

    def __init__(self, x: float, y: float, direction: int) -> None:
        self.rect = pygame.Rect(0, 0, WIDTH, HEIGHT)
        self.rect.center = (round(x), round(y))
        self.velocity_x = SPEED * (1 if direction >= 0 else -1)
        self.lifetime = LIFETIME
        self.alive = True

    def update(
        self,
        dt: float,
        solids: list[pygame.Rect],
        bounds: pygame.Rect,
    ) -> None:
        if not self.alive:
            return

        self.rect.x += int(round(self.velocity_x * dt))
        self.lifetime -= dt

        if self.lifetime <= 0.0:
            self.alive = False
            return

        for solid in solids:
            if self.rect.colliderect(solid):
                self.alive = False
                return

        if not bounds.colliderect(self.rect):
            self.alive = False

    def draw(self, surface: pygame.Surface, camera: object) -> None:
        rect = camera.apply(self.rect)  # type: ignore[attr-defined]
        direction = 1 if self.velocity_x > 0 else -1
        cola = 12 * direction
        pygame.draw.line(
            surface,
            (255, 176, 72),
            (rect.centerx, rect.centery),
            (rect.centerx - cola, rect.centery),
            3,
        )
        pygame.draw.rect(surface, (255, 196, 90), rect, border_radius=3)
        pygame.draw.rect(
            surface,
            (255, 250, 220),
            (rect.x + 3, rect.y + 2, 5, 2),
            border_radius=1,
        )
