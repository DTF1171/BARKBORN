"""Sistema ligero de partículas para impactos, monedas y derrotas."""

from __future__ import annotations

import math
import random

import pygame


class Particle:
    """Partícula circular con gravedad ligera y desvanecido."""

    __slots__ = ("position", "velocity", "life", "max_life", "color", "radius", "gravity")

    def __init__(
        self,
        x: float,
        y: float,
        vx: float,
        vy: float,
        life: float,
        color: tuple[int, int, int],
        radius: int,
        gravity: float = 420.0,
    ) -> None:
        self.position = pygame.Vector2(x, y)
        self.velocity = pygame.Vector2(vx, vy)
        self.life = life
        self.max_life = life
        self.color = color
        self.radius = radius
        self.gravity = gravity


class ParticleSystem:
    """Colección de partículas con actualización y dibujo acotados."""

    MAX_PARTICLES = 220

    def __init__(self) -> None:
        self.particles: list[Particle] = []

    def clear(self) -> None:
        self.particles.clear()

    def burst(
        self,
        x: float,
        y: float,
        color: tuple[int, int, int],
        count: int = 8,
        speed: float = 160.0,
        life: float = 0.45,
    ) -> None:
        if len(self.particles) >= self.MAX_PARTICLES:
            return
        for _ in range(count):
            ang = random.uniform(0.0, math.tau)
            mag = random.uniform(speed * 0.35, speed)
            self.particles.append(
                Particle(
                    x,
                    y,
                    math.cos(ang) * mag,
                    math.sin(ang) * mag - 40.0,
                    random.uniform(life * 0.6, life),
                    color,
                    random.randint(2, 4),
                )
            )

    def sparkle(
        self,
        x: float,
        y: float,
        color: tuple[int, int, int],
        count: int = 6,
    ) -> None:
        self.burst(x, y, color, count=count, speed=90.0, life=0.5)

    def update(self, dt: float) -> None:
        vivos: list[Particle] = []
        for p in self.particles:
            p.life -= dt
            if p.life <= 0.0:
                continue
            p.velocity.y += p.gravity * dt
            p.position.x += p.velocity.x * dt
            p.position.y += p.velocity.y * dt
            vivos.append(p)
        self.particles = vivos

    def draw(self, surface: pygame.Surface, camera: object) -> None:
        offset_x = camera.x  # type: ignore[attr-defined]
        for p in self.particles:
            alpha = max(0.0, min(1.0, p.life / max(0.001, p.max_life)))
            radius = max(1, int(p.radius * (0.4 + alpha * 0.9)))
            color = (
                min(255, int(p.color[0] + (255 - p.color[0]) * (1 - alpha) * 0.4)),
                min(255, int(p.color[1] + (255 - p.color[1]) * (1 - alpha) * 0.4)),
                min(255, int(p.color[2] + (255 - p.color[2]) * (1 - alpha) * 0.4)),
            )
            px = int(p.position.x - offset_x)
            py = int(p.position.y)
            if -8 <= px <= surface.get_width() + 8 and -8 <= py <= surface.get_height() + 8:
                pygame.draw.circle(surface, color, (px, py), radius)


__all__ = ["Particle", "ParticleSystem"]
