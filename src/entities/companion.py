"""Compañeros Apolo y Luna: seguimiento y habilidades de apoyo."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

import pygame

from systems.physics import (
    apply_gravity,
    clamp_axis,
    move_body,
    move_toward,
)

if TYPE_CHECKING:
    from entities.player import Player

WIDTH = 36
HEIGHT = 26
SPEED = 255.0
ACCELERATION = 2400.0
JUMP_SPEED = 560.0
FOLLOW_DISTANCE = 46.0
JUMP_TRIGGER = 26.0
ABILITY_COOLDOWN = 12.0


@dataclass(frozen=True)
class CompanionProfile:
    """Datos de presentación y habilidad de un compañero."""

    name: str
    ability: str
    description: str
    duration: float
    body: tuple[int, int, int]
    chest: tuple[int, int, int]
    ear: tuple[int, int, int]


PROFILES: dict[str, CompanionProfile] = {
    "apolo": CompanionProfile(
        name="APOLO",
        ability="RASTREO",
        description="Distrae a los enemigos (4 s)",
        duration=4.0,
        body=(222, 204, 166),
        chest=(248, 244, 232),
        ear=(196, 172, 132),
    ),
    "luna": CompanionProfile(
        name="LUNA",
        ability="BLOQUEO",
        description="Bloquea el próximo impacto (6 s)",
        duration=6.0,
        body=(44, 42, 48),
        chest=(240, 238, 232),
        ear=(32, 30, 36),
    ),
}

COMPANION_ORDER = ("apolo", "luna")


def draw_companion_icon(
    surface: pygame.Surface,
    kind: str,
    center: tuple[int, int],
    scale: float = 1.0,
    facing: int = 1,
) -> None:
    """Dibuja una representación provisional reutilizable del compañero."""
    perfil = PROFILES[kind]
    cx, cy = center
    s = scale
    body = perfil.body
    chest = perfil.chest
    ear = perfil.ear

    ancho = int(44 * s)
    alto = int(22 * s)
    pygame.draw.ellipse(
        surface,
        body,
        (cx - ancho // 2, cy - alto // 2, ancho, alto),
    )

    # Cola detrás del cuerpo.
    pygame.draw.line(
        surface,
        body,
        (cx - facing * int(20 * s), cy),
        (cx - facing * int(29 * s), cy - int(11 * s)),
        max(2, int(3 * s)),
    )

    # Mancha del pecho.
    pygame.draw.ellipse(
        surface,
        chest,
        (
            cx + facing * int(4 * s) - int(7 * s),
            cy + int(1 * s),
            int(14 * s),
            int(16 * s),
        ),
    )

    head_x = cx + facing * int(15 * s)
    head_y = cy - int(6 * s)
    pygame.draw.circle(
        surface, body, (head_x, head_y), max(3, int(11 * s))
    )

    # Orejas.
    pygame.draw.polygon(
        surface,
        ear,
        [
            (head_x - int(9 * s), head_y - int(6 * s)),
            (head_x - int(4 * s), head_y - int(17 * s)),
            (head_x + int(1 * s), head_y - int(6 * s)),
        ],
    )
    pygame.draw.polygon(
        surface,
        ear,
        [
            (head_x + int(1 * s), head_y - int(7 * s)),
            (head_x + int(8 * s), head_y - int(16 * s)),
            (head_x + facing * int(10 * s), head_y - int(4 * s)),
        ],
    )

    # Hocico, nariz y ojo.
    pygame.draw.ellipse(
        surface,
        chest,
        (
            head_x + (int(5 * s) if facing > 0 else -int(15 * s)),
            head_y + int(2 * s),
            int(11 * s),
            int(7 * s),
        ),
    )
    pygame.draw.circle(
        surface,
        (30, 28, 30),
        (head_x + facing * int(11 * s), head_y + int(4 * s)),
        max(1, int(2 * s)),
    )
    pygame.draw.circle(
        surface,
        (34, 32, 36),
        (head_x + facing * int(4 * s), head_y - int(2 * s)),
        max(1, round(1.6 * s)),
    )


class Companion:
    """Perro de apoyo que sigue a Dahiana y activa su habilidad."""

    def __init__(self, kind: str, x: float, y: float) -> None:
        if kind not in PROFILES:
            raise ValueError(f"Compañero desconocido: {kind}")
        self.kind = kind
        self.profile = PROFILES[kind]
        self.rect = pygame.Rect(0, 0, WIDTH, HEIGHT)
        self.velocity = pygame.Vector2(0.0, 0.0)
        self.reset(x, y)

    def reset(self, x: float, y: float) -> None:
        self.rect.topleft = (round(x), round(y))
        self.velocity.update(0.0, 0.0)
        self.facing = 1
        self.on_ground = False
        self.cooldown_remaining = 0.0
        self.effect_timer = 0.0
        self.anim_time = 0.0

    @property
    def ready(self) -> bool:
        return self.cooldown_remaining <= 0.0

    def update(
        self,
        dt: float,
        player: "Player",
        solids: list[pygame.Rect],
        bounds: pygame.Rect,
    ) -> None:
        self.anim_time += dt
        self.cooldown_remaining = max(0.0, self.cooldown_remaining - dt)
        self.effect_timer = max(0.0, self.effect_timer - dt)

        target_x = player.rect.centerx - player.facing * FOLLOW_DISTANCE
        dx = target_x - self.rect.centerx

        if abs(dx) > 6.0:
            desired = max(-SPEED, min(SPEED, dx * 8.0))
        else:
            desired = 0.0
        self.velocity.x = move_toward(
            self.velocity.x, desired, ACCELERATION * dt
        )

        if abs(dx) > 2.0:
            self.facing = 1 if dx > 0 else -1

        if (
            self.on_ground
            and player.rect.bottom < self.rect.bottom - JUMP_TRIGGER
            and abs(dx) < 170.0
        ):
            self.velocity.y = -JUMP_SPEED
            self.on_ground = False

        apply_gravity(self, dt)
        on_ground, _ = move_body(self, dt, solids)
        self.on_ground = on_ground
        clamp_axis(self.rect, bounds)

    def try_ability(self) -> bool:
        """Activa la habilidad si no está en enfriamiento."""
        if self.cooldown_remaining > 0.0:
            return False
        self.cooldown_remaining = ABILITY_COOLDOWN
        self.effect_timer = self.profile.duration
        return True

    def draw(self, surface: pygame.Surface, camera: object) -> None:
        rect = camera.apply(self.rect)  # type: ignore[attr-defined]
        if not camera.visible(self.rect):  # type: ignore[attr-defined]
            return

        pygame.draw.ellipse(
            surface,
            (28, 32, 26),
            (rect.centerx - 17, rect.bottom - 4, 34, 6),
        )
        draw_companion_icon(
            surface,
            self.kind,
            rect.center,
            scale=0.8,
            facing=self.facing,
        )

        if self.effect_timer > 0.0:
            color = (255, 214, 120) if self.kind == "apolo" else (126, 214, 255)
            pulso = 3 * (int(self.anim_time * 6) % 2)
            pygame.draw.circle(
                surface,
                color,
                rect.center,
                24 + pulso,
                2,
            )
