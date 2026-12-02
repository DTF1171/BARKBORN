"""Dahiana: protagonista controlable del run and gun."""

from __future__ import annotations

import math

import pygame

from systems import graphics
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
COYOTE_TIME = 0.10
JUMP_BUFFER_TIME = 0.14
SHOOT_COOLDOWN = 0.22
RAPID_COOLDOWN = 0.11
MAX_HEALTH = 5
INVULNERABLE_TIME = 1.1
SHIELD_BLOCK_TIME = 0.6
MUZZLE_TIME = 0.07
RAPID_TIME = 12.0

OUTLINE = (34, 24, 22)
SKIN = (214, 162, 118)
SKIN_SHADE = (176, 124, 88)
HAIR = (58, 36, 28)
HAIR_LIGHT = (96, 62, 42)
SHIRT = (244, 236, 218)
SHIRT_SHADE = (210, 200, 182)
BANDANA = (206, 48, 40)
BANDANA_DARK = (156, 30, 26)
PANTS = (92, 106, 62)
PANTS_DARK = (66, 78, 44)
BOOTS = (118, 76, 44)
BOOTS_DARK = (76, 48, 28)
BACKPACK = (140, 96, 56)
BACKPACK_DARK = (100, 66, 38)
GUN = (68, 70, 82)
GUN_LIGHT = (118, 122, 138)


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
        self.coyote_timer = 0.0
        self.jump_buffer_timer = 0.0
        self.health = MAX_HEALTH
        self.invulnerable_timer = 0.0
        self.shield_timer = 0.0
        self.shoot_timer = 0.0
        self.muzzle_timer = 0.0
        self.rapid_timer = 0.0
        self.hurt_timer = 0.0
        self.anim_time = 0.0

    @property
    def alive(self) -> bool:
        return self.health > 0

    @property
    def center(self) -> tuple[int, int]:
        return self.rect.center

    @property
    def max_health(self) -> int:
        return MAX_HEALTH

    @property
    def cooldown(self) -> float:
        return RAPID_COOLDOWN if self.rapid_timer > 0.0 else SHOOT_COOLDOWN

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
        self.rapid_timer = max(0.0, self.rapid_timer - dt)
        self.hurt_timer = max(0.0, self.hurt_timer - dt)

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

        # Salto tolerante: guarda la pulsación un instante (buffer) y permite
        # saltar poco después de abandonar una cornisa (tiempo coyote). Así el
        # salto funciona aunque se pulse justo al aterrizar o al caminar.
        self.jump_buffer_timer = max(0.0, self.jump_buffer_timer - dt)
        if jump_pressed:
            self.jump_buffer_timer = JUMP_BUFFER_TIME
        if self.on_ground:
            self.coyote_timer = COYOTE_TIME
        else:
            self.coyote_timer = max(0.0, self.coyote_timer - dt)

        if self.jump_buffer_timer > 0.0 and self.coyote_timer > 0.0:
            self.velocity.y = -JUMP_SPEED
            self.on_ground = False
            self.coyote_timer = 0.0
            self.jump_buffer_timer = 0.0

        apply_gravity(self, dt)
        on_ground, _ = move_body(self, dt, solids)
        self.on_ground = on_ground
        if on_ground:
            self.coyote_timer = COYOTE_TIME
        clamp_axis(self.rect, bounds)

    def try_shoot(self) -> bool:
        """Inicia un disparo si la cadencia lo permite."""
        if self.shoot_timer > 0.0:
            return False
        self.shoot_timer = self.cooldown
        self.muzzle_timer = MUZZLE_TIME
        return True

    def muzzle_position(self) -> tuple[int, int]:
        return (
            self.rect.centerx + self.facing * 18,
            self.rect.centery - 6,
        )

    def add_shield(self, seconds: float) -> None:
        self.shield_timer = max(self.shield_timer, seconds)

    def activate_rapid(self, seconds: float = RAPID_TIME) -> None:
        self.rapid_timer = max(self.rapid_timer, seconds)

    def heal(self, amount: int = 1) -> None:
        self.health = min(MAX_HEALTH, self.health + max(0, amount))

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
        self.hurt_timer = 0.28
        return "hit"

    # ------------------------------------------------------------------
    # Dibujo caricaturesco con contorno
    # ------------------------------------------------------------------
    def draw(self, surface: pygame.Surface, camera: object) -> None:
        rect = camera.apply(self.rect)  # type: ignore[attr-defined]
        blink = (
            self.invulnerable_timer > 0.0
            and self.shield_timer <= 0.0
            and int(self.invulnerable_timer * 20) % 2 == 0
        )

        pygame.draw.ellipse(
            surface,
            (26, 30, 24),
            (rect.centerx - 15, rect.bottom - 5, 30, 8),
        )
        if blink:
            return

        cx = rect.centerx
        base = rect.bottom
        facing = self.facing
        run = abs(self.velocity.x) > 20 and self.on_ground
        swing = 0
        if run:
            swing = 3 if int(self.anim_time * 12) % 2 == 0 else -3
        elif not self.on_ground:
            swing = 2

        # Estelas y polvo de carrera: acentúan la velocidad sin alterar la física.
        if abs(self.velocity.x) > 150.0:
            for indice in range(2):
                fase = (self.anim_time * 8.0 + indice * 0.43) % 1.0
                x = cx - facing * int(19 + fase * 18)
                y = base - 31 + indice * 14
                pygame.draw.line(
                    surface,
                    (216, 244, 244),
                    (x, y),
                    (x - facing * (6 + int(fase * 5)), y),
                    1,
                )
        if run:
            for indice in range(3):
                fase = (self.anim_time * 5.0 + indice / 3.0) % 1.0
                px = cx - facing * int(5 + fase * 17)
                py = base - 3 - indice * 2 - int(fase * 5)
                pygame.draw.circle(
                    surface,
                    (204, 190, 158),
                    (px, py),
                    max(1, 3 - indice),
                )

        # Cabello detrás del cuerpo (mechones con Bézier).
        hair_wave = math.sin(self.anim_time * 6.0) * 2.5
        for i in range(4):
            start = (cx - facing * 2, base - 44 + i * 4)
            end = (
                cx - facing * (13 + i * 3) + hair_wave,
                base - 40 + i * 9,
            )
            mid = (
                cx - facing * 12,
                base - 44 + i * 6 - 6,
            )
            pts = graphics.quadratic_bezier(start, mid, end, steps=8)
            for a, b in zip(pts, pts[1:]):
                graphics.draw_bresenham_line(surface, HAIR, a, b)
                graphics.draw_bresenham_line(surface, HAIR_LIGHT, (a[0] + 1, a[1]), (b[0] + 1, b[1]))

        # Mochila.
        pygame.draw.rect(
            surface,
            BACKPACK,
            (cx - facing * 15 - 5, base - 38, 11, 19),
            border_radius=4,
        )
        pygame.draw.rect(
            surface,
            BACKPACK_DARK,
            (cx - facing * 15 - 5, base - 38, 11, 19),
            2,
            border_radius=4,
        )

        # Piernas y botas.
        for i, offset in enumerate((-5, 5)):
            sw = swing if i == 0 else -swing
            lx = cx + offset - 4
            pygame.draw.rect(
                surface, OUTLINE, (lx - 1, base - 24, 9, 17), border_radius=3
            )
            pygame.draw.rect(
                surface, PANTS, (lx, base - 24 + sw, 7, 15), border_radius=3
            )
            pygame.draw.rect(
                surface, PANTS_DARK, (lx, base - 16 + sw, 7, 4), border_radius=2
            )
            pygame.draw.rect(
                surface,
                OUTLINE,
                (lx - 2, base - 11 + sw, 12, 8),
                border_radius=3,
            )
            pygame.draw.rect(
                surface,
                BOOTS,
                (lx - 1 + facing, base - 10 + sw, 11, 6),
                border_radius=2,
            )

        # Torso.
        torso = pygame.Rect(cx - 9, base - 38, 18, 18)
        pygame.draw.rect(surface, OUTLINE, torso.inflate(4, 4), border_radius=6)
        pygame.draw.rect(surface, SHIRT, torso, border_radius=5)
        pygame.draw.rect(
            surface, SHIRT_SHADE, (torso.x, torso.bottom - 5, torso.width, 5)
        )
        pygame.draw.rect(
            surface,
            (188, 148, 104),
            (torso.x + 3, torso.bottom - 6, torso.width - 6, 4),
            border_radius=2,
        )
        pygame.draw.rect(
            surface, (220, 220, 220), (cx - 2, torso.y + 2, 4, 3)
        )

        # Brazo trasero.
        pygame.draw.line(
            surface, OUTLINE, (cx - 6, base - 34), (cx - 11, base - 24), 6
        )
        pygame.draw.line(
            surface, SKIN, (cx - 6, base - 34), (cx - 11, base - 24), 4
        )

        # Cabeza.
        head = (cx + facing * 2, base - 46)
        pygame.draw.circle(surface, OUTLINE, head, 11)
        pygame.draw.circle(surface, SKIN, head, 9)
        pygame.draw.circle(
            surface, HAIR, (head[0] - facing * 2, head[1] - 3), 9
        )
        pygame.draw.polygon(
            surface,
            HAIR,
            [
                (head[0] - 8, head[1] - 2),
                (head[0] + facing * 8, head[1] - 6),
                (head[0] + facing * 3, head[1] + 2),
            ],
        )
        # Ojo y boca.
        pygame.draw.circle(
            surface, (250, 248, 244), (head[0] + facing * 4, head[1]), 3
        )
        pygame.draw.circle(
            surface, (52, 34, 26), (head[0] + facing * 5, head[1]), 1
        )
        pygame.draw.arc(
            surface,
            (150, 74, 60),
            (head[0] + facing * 1 - 3, head[1] + 4, 7, 5),
            3.5,
            5.8,
            1,
        )
        graphics.draw_midpoint_circle(
            surface, (196, 150, 92), (head[0] + facing * 6, head[1] - 8), 2
        )

        # Pañoleta roja al cuello.
        pygame.draw.polygon(
            surface,
            OUTLINE,
            [
                (cx - 9, base - 40),
                (cx + 9, base - 40),
                (cx + 7, base - 34),
                (cx - 7, base - 34),
            ],
        )
        pygame.draw.polygon(
            surface,
            BANDANA,
            [
                (cx - 8, base - 39),
                (cx + 8, base - 39),
                (cx + 6, base - 35),
                (cx - 6, base - 35),
            ],
        )
        pygame.draw.polygon(
            surface,
            BANDANA_DARK,
            [
                (cx - 6, base - 36),
                (cx - facing * 14, base - 28 + hair_wave),
                (cx - facing * 8, base - 24),
            ],
        )

        # Brazo y arma.
        shoulder = (cx, base - 33)
        hand = (cx + facing * 15, base - 30)
        pygame.draw.line(surface, OUTLINE, shoulder, hand, 7)
        pygame.draw.line(surface, SKIN, shoulder, hand, 5)
        pygame.draw.circle(surface, (60, 58, 64), hand, 3)
        gun_x = hand[0] if facing > 0 else hand[0] - 16
        pygame.draw.rect(
            surface, OUTLINE, (gun_x - 2, hand[1] - 5, 20, 9), border_radius=2
        )
        pygame.draw.rect(
            surface, GUN, (gun_x - 1, hand[1] - 4, 18, 7), border_radius=2
        )
        pygame.draw.rect(
            surface, GUN_LIGHT, (gun_x + 6, hand[1] - 4, 8, 2), border_radius=1
        )
        if facing < 0:
            pygame.draw.rect(
                surface, GUN, (hand[0] + 2, hand[1] - 8, 6, 5), border_radius=2
            )

        if self.muzzle_timer > 0.0:
            mx, my = hand[0] + facing * 20, hand[1] - 1
            glow = pygame.Surface((34, 34), pygame.SRCALPHA)
            pygame.draw.circle(glow, (255, 196, 92, 150), (17, 17), 16)
            pygame.draw.circle(glow, (255, 240, 200, 220), (17, 17), 9)
            pyro = (255, 232, 150)
            for i in range(6):
                ang = i / 6.0 * math.tau
                graphics.draw_bresenham_line(
                    surface,
                    pyro,
                    (mx, my),
                    (mx + int(math.cos(ang) * 11), my + int(math.sin(ang) * 11)),
                )
            pygame.draw.circle(surface, (255, 252, 220), (mx, my), 5)
            surface.blit(glow, (mx - 17, my - 17))

        if self.rapid_timer > 0.0:
            for i in range(3):
                ang = self.anim_time * 8 + i * math.tau / 3
                px = cx + int(math.cos(ang) * 18)
                py = base - 28 + int(math.sin(ang) * 8)
                graphics.draw_midpoint_circle(surface, (255, 214, 92), (px, py), 2)

        if self.shield_timer > 0.0:
            radio = 26 + int(2 * math.sin(self.anim_time * 10.0))
            for i in range(0, 360, 18):
                ang = math.radians(i + self.anim_time * 90)
                px = rect.centerx + int(math.cos(ang) * radio)
                py = rect.centery + int(math.sin(ang) * radio)
                pygame.draw.circle(surface, (130, 226, 255), (px, py), 2)
            bubble = pygame.Surface((radio * 2 + 8, radio * 2 + 8), pygame.SRCALPHA)
            pygame.draw.circle(
                bubble,
                (110, 210, 250, 42),
                (radio + 4, radio + 4),
                radio,
            )
            surface.blit(
                bubble, (rect.centerx - radio - 4, rect.centery - radio - 4)
            )
