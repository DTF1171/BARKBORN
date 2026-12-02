"""Proyectiles de energía de Dahiana y de los enemigos escupidores."""

from __future__ import annotations

import math

import pygame

from systems import graphics

WIDTH = 12
HEIGHT = 6
SPEED = 640.0
LIFETIME = 1.5


class Projectile:
    """Bala horizontal de energía con vida limitada y colisión sólida."""

    def __init__(
        self,
        x: float,
        y: float,
        direction: int,
        speed: float = SPEED,
    ) -> None:
        self.rect = pygame.Rect(0, 0, WIDTH, HEIGHT)
        self.rect.center = (round(x), round(y))
        self.velocity_x = speed * (1 if direction >= 0 else -1)
        self.lifetime = LIFETIME
        self.alive = True
        self.time = 0.0

    def update(
        self,
        dt: float,
        solids: list[pygame.Rect],
        bounds: pygame.Rect,
    ) -> None:
        if not self.alive:
            return

        self.time += dt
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
        pulso = 0.5 + 0.5 * math.sin(self.time * 42.0)
        cola = int((19 + 7 * pulso) * direction)

        pygame.draw.line(
            surface,
            (242, 126, 34),
            (rect.centerx, rect.centery),
            (rect.centerx - cola, rect.centery),
            5,
        )
        pygame.draw.line(
            surface,
            (255, 226, 140),
            (rect.centerx, rect.centery),
            (rect.centerx - cola + 5 * direction, rect.centery),
            2,
        )
        for indice in range(2):
            distancia = 9 + indice * 8 + int(pulso * 4)
            pygame.draw.circle(
                surface,
                (255, 198, 82),
                (rect.centerx - direction * distancia, rect.centery + (1 if indice else -1)),
                1,
            )
        pygame.draw.ellipse(surface, (255, 176, 62), rect.inflate(6, 6))
        pygame.draw.ellipse(surface, (255, 232, 150), rect)
        pygame.draw.circle(surface, (255, 252, 232), rect.center, 2)


class EnemyProjectile:
    """Orbe arcano lanzado por los enemigos escupidores."""

    def __init__(
        self,
        x: float,
        y: float,
        target: tuple[float, float],
        speed: float = 230.0,
    ) -> None:
        self.rect = pygame.Rect(0, 0, 12, 12)
        self.rect.center = (round(x), round(y))
        dx = target[0] - x
        dy = target[1] - y
        length = math.hypot(dx, dy) or 1.0
        self.velocity = pygame.Vector2(dx / length * speed, dy / length * speed)
        self.lifetime = 3.6
        self.alive = True
        self.time = 0.0

    def update(
        self,
        dt: float,
        solids: list[pygame.Rect],
        bounds: pygame.Rect,
    ) -> None:
        if not self.alive:
            return
        self.time += dt
        self.lifetime -= dt
        self.rect.x += int(round(self.velocity.x * dt))
        self.rect.y += int(round(self.velocity.y * dt))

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
        cx, cy = rect.center
        pygame.draw.circle(surface, (84, 24, 96), (cx, cy), 9)
        pygame.draw.circle(surface, (168, 66, 196), (cx, cy), 6)
        graphics.draw_midpoint_circle(surface, (255, 140, 236), (cx, cy), 4)
        for i in range(3):
            ang = self.time * 9 + i * math.tau / 3
            px = cx + int(math.cos(ang) * 10)
            py = cy + int(math.sin(ang) * 10)
            pygame.draw.circle(surface, (232, 154, 255), (px, py), 2)
