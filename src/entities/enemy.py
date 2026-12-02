"""Enemigos del juego: acechador, guardián, escupidor y coloso."""

from __future__ import annotations

import math
from dataclasses import dataclass

import pygame

from systems.physics import apply_gravity, move_body

HIT_FLASH_TIME = 0.12
OUTLINE = (38, 22, 44)


@dataclass(frozen=True)
class EnemyKind:
    """Parámetros de comportamiento y presentación de cada tipo."""

    width: int
    height: int
    health: int
    speed: float
    score: int
    ranged: bool = False
    attack_range: float = 340.0
    cooldown: float = 2.2
    body: tuple[int, int, int] = (122, 62, 168)
    belly: tuple[int, int, int] = (232, 206, 214)
    frill: tuple[int, int, int] = (224, 64, 112)
    accent: tuple[int, int, int] = (255, 214, 92)


ENEMY_KINDS: dict[str, EnemyKind] = {
    "stalker": EnemyKind(
        width=34,
        height=30,
        health=2,
        speed=58.0,
        score=50,
        body=(122, 62, 168),
        belly=(234, 210, 220),
        frill=(226, 66, 116),
    ),
    "guard": EnemyKind(
        width=40,
        height=42,
        health=4,
        speed=42.0,
        score=90,
        body=(88, 62, 148),
        belly=(206, 196, 232),
        frill=(198, 74, 148),
        accent=(255, 238, 150),
    ),
    "spitter": EnemyKind(
        width=34,
        height=38,
        health=3,
        speed=30.0,
        score=120,
        ranged=True,
        attack_range=360.0,
        cooldown=2.0,
        body=(142, 74, 186),
        belly=(240, 214, 226),
        frill=(238, 92, 132),
        accent=(255, 246, 150),
    ),
    "colossus": EnemyKind(
        width=64,
        height=72,
        health=8,
        speed=36.0,
        score=300,
        body=(104, 48, 146),
        belly=(228, 198, 214),
        frill=(236, 72, 120),
        accent=(255, 200, 84),
    ),
}

# Compatibilidad con la Fase 003.
WIDTH = ENEMY_KINDS["stalker"].width
HEIGHT = ENEMY_KINDS["stalker"].height
MAX_HEALTH = ENEMY_KINDS["stalker"].health
SPEED = ENEMY_KINDS["stalker"].speed
BODY = ENEMY_KINDS["stalker"].body
BELLY = ENEMY_KINDS["stalker"].belly
DARK = OUTLINE
EYE = ENEMY_KINDS["stalker"].accent


class Enemy:
    """Criatura que patrulla, daña al contacto y (si escupe) dispara."""

    def __init__(
        self,
        x: float,
        y: float,
        patrol: int = 70,
        kind: str = "stalker",
    ) -> None:
        if kind not in ENEMY_KINDS:
            kind = "stalker"
        self.kind = kind
        self.spec = ENEMY_KINDS[kind]
        self.rect = pygame.Rect(
            round(x), round(y), self.spec.width, self.spec.height
        )
        self.velocity = pygame.Vector2(0.0, 0.0)
        self.spawn_x = float(self.rect.centerx)
        self.patrol = patrol
        self.facing = 1
        self.health = self.spec.health
        self.max_health = self.spec.health
        self.alive = True
        self.on_ground = False
        self.hit_flash = 0.0
        self.distracted_timer = 0.0
        self.anim_time = 0.0
        self.attack_timer = 0.6
        self.shot_requested = False

    @property
    def distracted(self) -> bool:
        return self.distracted_timer > 0.0

    @property
    def score_value(self) -> int:
        return self.spec.score

    @property
    def contact_damage(self) -> int:
        return 1

    def update(
        self,
        dt: float,
        solids: list[pygame.Rect],
        bounds: pygame.Rect,
        player: object | None = None,
    ) -> None:
        if not self.alive:
            return

        self.anim_time += dt
        self.hit_flash = max(0.0, self.hit_flash - dt)
        self.distracted_timer = max(0.0, self.distracted_timer - dt)
        self.attack_timer = max(0.0, self.attack_timer - dt)
        self.shot_requested = False

        objetivo = None
        distancia = 9999.0
        if player is not None:
            px = player.rect.centerx  # type: ignore[attr-defined]
            py = player.rect.centery  # type: ignore[attr-defined]
            distancia = math.hypot(px - self.rect.centerx, py - self.rect.centery)
            if self.spec.ranged and distancia <= self.spec.attack_range:
                objetivo = player
                self.facing = 1 if px >= self.rect.centerx else -1

        if self.spec.ranged and objetivo is not None and not self.distracted:
            if self.attack_timer <= 0.0:
                self.attack_timer = self.spec.cooldown
                self.shot_requested = True
            self.velocity.x = 0.0
        elif self.distracted_timer > 0.0:
            self.velocity.x = 0.0
        else:
            if self.on_ground:
                ahead_x = (
                    self.rect.centerx
                    + self.facing * (self.rect.width // 2 + 4)
                )
                probe = pygame.Rect(ahead_x, self.rect.bottom + 2, 4, 12)
                if not any(probe.colliderect(s) for s in solids):
                    self.facing *= -1

            if self.rect.centerx > self.spawn_x + self.patrol:
                self.facing = -1
            elif self.rect.centerx < self.spawn_x - self.patrol:
                self.facing = 1

            self.velocity.x = self.facing * self.spec.speed

        apply_gravity(self, dt)
        on_ground, hit_wall = move_body(self, dt, solids)
        self.on_ground = on_ground
        if hit_wall:
            self.facing *= -1

        self.rect.x = max(
            bounds.left, min(bounds.right - self.rect.width, self.rect.x)
        )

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
        self.velocity.x = 0.0

    def muzzle_position(self) -> tuple[int, int]:
        return (
            self.rect.centerx + self.facing * (self.rect.width // 2 + 6),
            self.rect.centery - 2,
        )

    # ------------------------------------------------------------------
    # Dibujo caricaturesco
    # ------------------------------------------------------------------
    def draw(self, surface: pygame.Surface, camera: object) -> None:
        if not camera.visible(self.rect):  # type: ignore[attr-defined]
            return
        rect = camera.apply(self.rect)  # type: ignore[attr-defined]
        spec = self.spec
        facing = self.facing
        cx = rect.centerx
        base = rect.bottom
        body = (248, 248, 246) if self.hit_flash > 0.0 else spec.body

        pygame.draw.ellipse(
            surface, (24, 26, 22, 90), (rect.x - 6, base - 6, rect.width + 12, 8)
        )

        bob = math.sin(self.anim_time * 8.0) * 2.0
        body_rect = pygame.Rect(
            rect.x + 2,
            rect.y + int(rect.height * 0.30 + bob),
            rect.width - 4,
            int(rect.height * 0.55),
        )
        pygame.draw.ellipse(surface, OUTLINE, body_rect.inflate(4, 4))
        pygame.draw.ellipse(surface, body, body_rect)
        pygame.draw.ellipse(
            surface,
            spec.belly,
            (
                body_rect.centerx - body_rect.width // 4,
                body_rect.centery + 2,
                body_rect.width // 2,
                max(5, body_rect.height // 2),
            ),
        )

        head_r = max(9, rect.width // 3)
        head = (
            cx + facing * (rect.width // 2 - head_r // 2),
            rect.y + int(rect.height * 0.28 + bob),
        )
        pygame.draw.circle(surface, OUTLINE, head, head_r + 2)
        pygame.draw.circle(surface, body, head, head_r)

        # Cresta/frills de púas.
        for i in range(3):
            fx = head[0] - facing * (head_r - 2) - i * facing * 5
            fy = head[1] - head_r + 2
            pygame.draw.polygon(
                surface,
                spec.frill,
                [
                    (fx, fy),
                    (fx - facing * 8, fy - 10 - i * 2),
                    (fx - facing * 2, fy + 2),
                ],
            )
        for i in range(2):
            bx = body_rect.x + 8 + i * (body_rect.width - 16)
            pygame.draw.polygon(
                surface,
                spec.frill,
                [
                    (bx, body_rect.y + 3),
                    (bx + 6, body_rect.y - 9),
                    (bx + 12, body_rect.y + 3),
                ],
            )

        # Ojo y hocico.
        eye = (head[0] + facing * 4, head[1] - 2)
        pygame.draw.circle(surface, spec.accent, eye, max(2, head_r // 3))
        pygame.draw.circle(surface, (28, 18, 20), eye, max(1, head_r // 6))
        pygame.draw.line(
            surface,
            OUTLINE,
            (head[0] + facing * head_r, head[1] + 2),
            (head[0] + facing * (head_r + 5), head[1] + 4),
            2,
        )
        pygame.draw.polygon(
            surface,
            (250, 250, 240),
            [
                (head[0] + facing * (head_r - 1), head[1] + 4),
                (head[0] + facing * (head_r + 4), head[1] + 5),
                (head[0] + facing * (head_r - 1), head[1] + 8),
            ],
        )

        # Patas.
        step = int(math.sin(self.anim_time * 10.0) * 3)
        leg_w = max(5, rect.width // 6)
        for i, offset in enumerate((-1, 1)):
            lx = rect.x + rect.width // 2 + offset * (rect.width // 4) - leg_w // 2
            ly = base - max(8, rect.height // 4)
            pygame.draw.rect(
                surface,
                OUTLINE,
                (lx - 1, ly - 1, leg_w + 2, max(8, rect.height // 4) + 2),
                border_radius=3,
            )
            pygame.draw.rect(
                surface,
                spec.body,
                (lx, ly, leg_w, max(8, rect.height // 4)),
                border_radius=3,
            )
            pygame.draw.ellipse(
                surface,
                spec.frill,
                (lx - 2, base - 6 + (step if i == 0 else -step), leg_w + 4, 6),
            )

        # Cola.
        tail_x = rect.x if facing > 0 else rect.right
        pygame.draw.lines(
            surface,
            OUTLINE,
            False,
            [
                (tail_x, body_rect.centery),
                (tail_x - facing * 14, body_rect.centery + 4),
                (tail_x - facing * 20, body_rect.centery - 6),
            ],
            5,
        )
        pygame.draw.lines(
            surface,
            spec.body,
            False,
            [
                (tail_x, body_rect.centery),
                (tail_x - facing * 14, body_rect.centery + 4),
                (tail_x - facing * 20, body_rect.centery - 6),
            ],
            3,
        )

        if self.distracted:
            mx = rect.centerx
            my = rect.y - 14
            pygame.draw.rect(surface, (255, 214, 90), (mx - 2, my, 4, 9))
            pygame.draw.circle(surface, (255, 214, 90), (mx, my + 13), 2)
            for i in range(2):
                ang = self.anim_time * 4 + i * math.pi
                graphics_pt = (
                    mx + int(math.cos(ang) * 12),
                    my - 4 + int(math.sin(ang) * 4),
                )
                pygame.draw.circle(surface, (255, 240, 160), graphics_pt, 2)

        self._draw_health_bar(surface, rect)

    def _draw_health_bar(self, surface: pygame.Surface, rect: pygame.Rect) -> None:
        if self.health >= self.max_health:
            return
        width = max(34, rect.width)
        x = rect.centerx - width // 2
        y = rect.y - 10
        pygame.draw.rect(surface, (24, 18, 20), (x - 2, y - 2, width + 4, 9), border_radius=3)
        pygame.draw.rect(surface, (92, 34, 40), (x, y, width, 5), border_radius=2)
        proportion = self.health / max(1, self.max_health)
        pygame.draw.rect(
            surface,
            (232, 68, 74),
            (x, y, max(0, int(width * proportion)), 5),
            border_radius=2,
        )
        pygame.draw.rect(
            surface,
            (255, 150, 150),
            (x, y, max(0, int(width * proportion)), 2),
            border_radius=1,
        )
