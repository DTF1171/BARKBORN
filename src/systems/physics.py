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
        # La dirección se fija antes de resolver: al anular la velocidad dentro
        # del bucle, las colisiones restantes deben seguir usando el signo
        # original para no teletransportar el cuerpo al lado equivocado.
        direction_x = 1 if velocity.x > 0 else -1
        previous = rect.copy()
        rect.x += int(round(velocity.x * dt))
        for solid in solids:
            if not rect.colliderect(solid):
                continue
            # Solo se resuelve como pared si el cuerpo ya se solapaba
            # verticalmente antes del desplazamiento y además cruza el borde
            # desde fuera. Sin esta comprobación, aterrizar sobre el borde de
            # una plataforma mientras se avanza empuja al cuerpo hasta el
            # extremo opuesto del sólido (teletransporte y caídas falsas).
            vertically_overlapping = (
                previous.bottom > solid.top and previous.top < solid.bottom
            )
            if not vertically_overlapping:
                continue
            if direction_x > 0:
                if previous.right > solid.left:
                    continue
                rect.right = solid.left
            else:
                if previous.left < solid.right:
                    continue
                rect.left = solid.right
            velocity.x = 0.0
            hit_wall = True

    on_ground = False
    if velocity.y:
        direction_y = 1 if velocity.y > 0 else -1
        rect.y += int(round(velocity.y * dt))
        for solid in solids:
            if not rect.colliderect(solid):
                continue
            if direction_y > 0:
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
