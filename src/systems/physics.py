"""Física compartida: gravedad, velocidad límite y colisión AABB."""

from __future__ import annotations

from collections.abc import Sequence

import pygame

GRAVITY = 1900.0
MAX_FALL_SPEED = 980.0


def move_toward(value: float, target: float, max_delta: float) -> float:
    """Acerca ``value`` a ``target`` sin superar ``max_delta``."""
    if value < target:
        return min(value + max_delta, target)
    return max(value - max_delta, target)


def apply_gravity(body: object, dt: float) -> None:
    """Aplica gravedad al cuerpo y limita la velocidad de caída."""
    body.velocity.y = min(  # type: ignore[attr-defined]
        body.velocity.y + GRAVITY * dt,  # type: ignore[attr-defined]
        MAX_FALL_SPEED,
    )


def move_body(
    body: object,
    dt: float,
    solids: Sequence[pygame.Rect],
) -> tuple[bool, bool]:
    """Mueve un cuerpo resolviendo colisiones sólidas.

    Devuelve ``(en_suelo, golpeo_pared)``. La resolución es por ejes para
    evitar que el cuerpo se atasque en esquinas.
    """
    velocity = body.velocity  # type: ignore[attr-defined]
    rect = body.rect  # type: ignore[attr-defined]

    hit_wall = False
    if velocity.x:
        rect.x += int(round(velocity.x * dt))
        for solid in solids:
            if not rect.colliderect(solid):
                continue
            if velocity.x > 0:
                rect.right = solid.left
            else:
                rect.left = solid.right
            velocity.x = 0.0
            hit_wall = True

    on_ground = False
    if velocity.y:
        rect.y += int(round(velocity.y * dt))
        for solid in solids:
            if not rect.colliderect(solid):
                continue
            if velocity.y > 0:
                rect.bottom = solid.top
                on_ground = True
            else:
                rect.top = solid.bottom
            velocity.y = 0.0

    return on_ground, hit_wall


def clamp_axis(rect: pygame.Rect, bounds: pygame.Rect) -> None:
    """Limita el cuerpo horizontalmente a los límites del escenario."""
    if rect.left < bounds.left:
        rect.left = bounds.left
    elif rect.right > bounds.right:
        rect.right = bounds.right
