"""Escenarios ilustrados por capas, plataformas de piedra y decoración."""

from __future__ import annotations

import math
import random

import pygame

from systems import graphics
from world.background import LevelBackground, load_stage_background
from world.level_loader import load_level_data

GROUND_TOP = 388
WIDTH = 2600
HEIGHT = 450

GRASS = (88, 142, 72)
GRASS_DARK = (62, 108, 54)
DIRT = (96, 74, 54)
DIRT_DARK = (66, 50, 38)
DIRT_EDGE = (54, 42, 34)

Crate = tuple[pygame.Rect, pygame.Surface]
Bridge = tuple[pygame.Rect, pygame.Surface]
Platform = tuple[pygame.Rect, pygame.Surface]


class MovingPlatform:
    """Plataforma móvil horizontal o vertical con desplazamiento senoidal."""

    def __init__(
        self,
        rect: tuple[int, int, int, int],
        axis: str = "x",
        travel: int = 40,
        speed: float = 52.0,
    ) -> None:
        self.rect = pygame.Rect(*rect)
        self.origin = pygame.Vector2(self.rect.topleft)
        self.axis = axis
        self.travel = float(travel)
        self.speed = float(speed)
        self.phase = 0.0
        self.delta = pygame.Vector2(0.0, 0.0)

    def update(self, dt: float) -> None:
        self.phase += dt * (self.speed / max(1.0, self.travel))
        offset = math.sin(self.phase) * self.travel
        nueva_x = self.origin.x + (offset if self.axis == "x" else 0.0)
        nueva_y = self.origin.y + (offset if self.axis == "y" else 0.0)
        self.delta.update(nueva_x - self.rect.x, nueva_y - self.rect.y)
        self.rect.x = round(nueva_x)
        self.rect.y = round(nueva_y)

    def draw(self, surface: pygame.Surface, camera: object) -> None:
        if not camera.visible(self.rect):  # type: ignore[attr-defined]
            return
        r = camera.apply(self.rect)  # type: ignore[attr-defined]
        pygame.draw.rect(surface, (96, 96, 116), r, border_radius=5)
        pygame.draw.rect(surface, (146, 148, 176), r, 3, border_radius=5)
        pygame.draw.rect(
            surface, (64, 64, 84), (r.x + 4, r.y + r.height - 5, r.width - 8, 4)
        )
        for i in range(3):
            cx = r.x + 14 + i * max(8, (r.width - 28) // 3)
            graphics.draw_midpoint_circle(
                surface, (126, 232, 255), (cx, r.centery), 3
            )


def _shade(color: tuple[int, int, int], amount: float) -> tuple[int, int, int]:
    """Aclara (amount > 0) u oscurece (amount < 0) un color RGB."""
    if amount >= 0:
        factor = amount
        return tuple(int(c + (255 - c) * factor) for c in color)  # type: ignore
    factor = -amount
    return tuple(int(c * (1.0 - factor)) for c in color)  # type: ignore


def _cloud(surface: pygame.Surface, x: int, y: int, scale: float, color) -> None:
    """Nube cartoon formada por elipses superpuestas."""
    base = [
        (0, 0, 74, 34),
        (-30, 8, 60, 26),
        (34, 6, 62, 28),
        (-8, -14, 46, 32),
        (18, -12, 40, 30),
    ]
    for dx, dy, w, h in base:
        pygame.draw.ellipse(
            surface,
            color,
            (
                x + int(dx * scale),
                y + int(dy * scale),
                int(w * scale),
                int(h * scale),
            ),
        )
    pygame.draw.ellipse(
        surface,
        _shade(color, -0.10),
        (x - int(24 * scale), y + int(16 * scale), int(96 * scale), int(14 * scale)),
    )


def _palm(
    surface: pygame.Surface,
    x: int,
    ground_y: int,
    height: int,
    palette: dict[str, tuple[int, int, int]],
    seed: int = 0,
) -> None:
    """Palmera tropical con tronco curvo (Bézier) y hojas en abanico."""
    rng = random.Random(seed + x)
    trunk = palette.get("ruin_shadow", (126, 114, 88))
    leaf_dark = palette.get("foliage_dark", (24, 88, 42))
    leaf_mid = palette.get("foliage_mid", (54, 154, 62))
    leaf_light = palette.get("foliage_light", (124, 206, 68))

    top_x = x + rng.randint(-26, 26)
    top_y = ground_y - height
    points = graphics.quadratic_bezier(
        (x, ground_y),
        (x + (top_x - x) * 0.25, ground_y - height * 0.55),
        (top_x, top_y),
        steps=14,
    )
    for i, (px, py) in enumerate(points[:-1]):
        nxt = points[i + 1]
        graphics.draw_bresenham_line(
            surface,
            trunk,
            (px, py),
            nxt,
            step=1,
        )
        graphics.draw_bresenham_line(
            surface,
            _shade(trunk, -0.18),
            (px + 3, py),
            (nxt[0] + 3, nxt[1]),
        )

    for i in range(7):
        ang = math.pi + (i / 6.0) * math.pi
        length = rng.randint(height // 3, height // 2)
        end_x = top_x + math.cos(ang) * length
        end_y = top_y + math.sin(ang) * length * 0.45 + rng.randint(-8, 10)
        mid_x = (top_x + end_x) / 2
        mid_y = min(top_y, end_y) - rng.randint(10, 26)
        pts = graphics.quadratic_bezier(
            (top_x, top_y), (mid_x, mid_y), (end_x, end_y), steps=10
        )
        color = (leaf_dark, leaf_mid, leaf_light)[i % 3]
        for a, b in zip(pts, pts[1:]):
            graphics.draw_bresenham_line(surface, color, a, b)
            graphics.draw_bresenham_line(
                surface, color, (a[0], a[1] + 2), (b[0], b[1] + 2)
            )
        for j in range(2, len(pts) - 1, 2):
            lx, ly = pts[j]
            pygame.draw.polygon(
                surface,
                color,
                [
                    (lx, ly),
                    (lx + 8, ly - 10),
                    (lx + 14, ly - 2),
                ],
            )

    for dx, dy in ((-4, 4), (4, 2), (0, 8)):
        graphics.draw_midpoint_circle(
            surface, (92, 64, 40), (top_x + dx, top_y + dy), 4
        )


def _ruin_arch(
    surface: pygame.Surface,
    x: int,
    base_y: int,
    width: int,
    height: int,
    palette: dict[str, tuple[int, int, int]],
) -> None:
    """Pórtico de piedra ancestral con bloques, musgo y glifos."""
    stone = palette.get("ruin_stone", (188, 172, 138))
    shadow = palette.get("ruin_shadow", (126, 114, 88))
    moss = palette.get("foliage_mid", (54, 154, 62))

    left = x
    top = base_y - height
    pillar = max(14, width // 4)
    block = 20
    for bx in (left, left + width - pillar):
        for by in range(top, base_y, block):
            pygame.draw.rect(
                surface,
                stone,
                (bx, by, pillar, min(block, base_y - by)),
                border_radius=3,
            )
            pygame.draw.rect(
                surface,
                shadow,
                (bx, by, pillar, min(block, base_y - by)),
                2,
                border_radius=3,
            )
            for gx in range(bx + 6, bx + pillar - 4, 12):
                pygame.draw.line(
                    surface, shadow, (gx, by + 6), (gx, by + block - 6), 1
                )

    lintel_h = max(16, block + 4)
    for bx in range(left - 6, left + width + 6, block):
        pygame.draw.rect(
            surface,
            stone,
            (bx, top, min(block, left + width + 6 - bx), lintel_h),
            border_radius=2,
        )
        pygame.draw.rect(
            surface,
            shadow,
            (bx, top, min(block, left + width + 6 - bx), lintel_h),
            2,
            border_radius=2,
        )

    pygame.draw.polygon(
        surface,
        _shade(stone, -0.06),
        [
            (left + pillar, top + lintel_h),
            (left + width // 2, top - 14),
            (left + width - pillar, top + lintel_h),
        ],
    )
    pygame.draw.polygon(
        surface,
        shadow,
        [
            (left + pillar, top + lintel_h),
            (left + width // 2, top - 14),
            (left + width - pillar, top + lintel_h),
        ],
        2,
    )

    for i in range(4):
        gx = left + pillar + 10 + i * 16
        gy = top + lintel_h + 14
        pygame.draw.rect(surface, shadow, (gx, gy, 9, 9), 2)
        pygame.draw.circle(surface, shadow, (gx + 4, gy + 4), 2)

    for i in range(5):
        my = top + 10 + i * (height // 5)
        pygame.draw.ellipse(
            surface,
            moss,
            (left - 4, my, pillar // 2, 10),
        )
        pygame.draw.ellipse(
            surface,
            moss,
            (left + width - pillar - 4, my + 8, pillar // 2, 9),
        )


def _bush(
    surface: pygame.Surface,
    x: int,
    base_y: int,
    radius: int,
    palette: dict[str, tuple[int, int, int]],
    seed: int = 0,
) -> None:
    """Arbusto frondoso formado por elipses de tres tonos."""
    rng = random.Random(seed + x)
    dark = palette.get("foliage_dark", (24, 88, 42))
    mid = palette.get("foliage_mid", (54, 154, 62))
    light = palette.get("foliage_light", (124, 206, 68))
    for i in range(7):
        ox = rng.randint(-radius, radius)
        oy = rng.randint(-radius // 2, radius // 3)
        r = rng.randint(radius // 2, radius)
        color = (dark, mid, mid, light)[i % 4]
        pygame.draw.ellipse(
            surface,
            color,
            (x + ox - r, base_y + oy - r // 2, r * 2, int(r * 1.25)),
        )


def _flower(
    surface: pygame.Surface,
    x: int,
    y: int,
    radius: int,
    color: tuple[int, int, int],
) -> None:
    """Flor tropical con pétalos (círculos) y centro amarillo."""
    for i in range(5):
        ang = (i / 5.0) * math.tau
        px = x + math.cos(ang) * radius
        py = y + math.sin(ang) * radius
        graphics.draw_midpoint_circle(surface, color, (int(px), int(py)), max(2, radius // 2))
    graphics.draw_midpoint_circle(surface, (255, 214, 92), (x, y), max(2, radius // 2))


def _frailejon(
    surface: pygame.Surface,
    x: int,
    base_y: int,
    height: int,
    palette: dict[str, tuple[int, int, int]],
    seed: int = 0,
) -> None:
    """Frailejón andino: tallo lanudo y roseta de hojas plateadas."""
    rng = random.Random(seed + x)
    tallo = (150, 158, 120)
    tallo_dark = (96, 108, 78)
    hoja = (176, 196, 150)
    hoja_light = (214, 228, 188)
    flor = (255, 214, 82)

    top_y = base_y - height
    pts = graphics.quadratic_bezier(
        (x, base_y),
        (x + rng.randint(-8, 8), base_y - height * 0.55),
        (x + rng.randint(-4, 4), top_y),
        steps=12,
    )
    for a, b in zip(pts, pts[1:]):
        graphics.draw_bresenham_line(surface, tallo_dark, (a[0] + 2, a[1]), (b[0] + 2, b[1]))
        graphics.draw_bresenham_line(surface, tallo, a, b)
        graphics.draw_bresenham_line(surface, tallo, (a[0] + 1, a[1]), (b[0] + 1, b[1]))

    for i in range(11):
        ang = math.pi + (i / 10.0) * math.pi
        length = rng.randint(12, 24)
        end = (
            int(x + math.cos(ang) * length),
            int(top_y + math.sin(ang) * length * 0.55 + 6),
        )
        mid = (
            (x + end[0]) // 2,
            min(top_y, end[1]) - rng.randint(2, 8),
        )
        color = hoja_light if i % 3 == 0 else hoja
        hoja_pts = graphics.quadratic_bezier((x, top_y + 4), mid, end, steps=6)
        for a, b in zip(hoja_pts, hoja_pts[1:]):
            graphics.draw_bresenham_line(surface, color, a, b)
            graphics.draw_bresenham_line(surface, color, (a[0], a[1] + 1), (b[0], b[1] + 1))

    for dx in (-4, 0, 4):
        graphics.draw_midpoint_circle(surface, flor, (x + dx, top_y - 2), 3)
    graphics.draw_midpoint_circle(surface, (248, 236, 168), (x, top_y - 4), 2)
    del palette


def _cactus(
    surface: pygame.Surface,
    x: int,
    base_y: int,
    height: int,
    palette: dict[str, tuple[int, int, int]],
    seed: int = 0,
) -> None:
    """Cactus columnar del desierto con brazos y espinas."""
    rng = random.Random(seed + x)
    verde = (86, 148, 72)
    verde_dark = (48, 96, 52)
    verde_light = (132, 190, 94)
    ancho = max(7, height // 6)
    top = base_y - height

    pygame.draw.rect(
        surface,
        verde_dark,
        (x - ancho // 2 - 2, top - 2, ancho + 4, height + 4),
        border_radius=ancho // 2 + 2,
    )
    pygame.draw.rect(
        surface,
        verde,
        (x - ancho // 2, top, ancho, height),
        border_radius=ancho // 2,
    )
    pygame.draw.line(
        surface, verde_light, (x - ancho // 4, top + 6), (x - ancho // 4, base_y - 6), 2
    )
    for brazo_lado in (-1, 1):
        brazo_y = top + rng.randint(height // 3, max(height // 3 + 2, height // 2))
        brazo_h = rng.randint(10, max(12, height // 3))
        brazo_x = x + brazo_lado * (ancho // 2 + 3)
        pygame.draw.rect(
            surface,
            verde_dark,
            (brazo_x - 4, brazo_y - 2, 9, brazo_h + 4),
            border_radius=5,
        )
        pygame.draw.rect(
            surface,
            verde,
            (brazo_x - 3, brazo_y, 7, brazo_h),
            border_radius=4,
        )
        pygame.draw.rect(
            surface,
            verde_dark,
            (min(brazo_x, x), brazo_y + brazo_h - 5, ancho // 2 + 4, 7),
            border_radius=4,
        )
        pygame.draw.rect(
            surface,
            verde,
            (min(brazo_x, x), brazo_y + brazo_h - 4, ancho // 2 + 3, 5),
            border_radius=3,
        )

    for i in range(5):
        sy = top + 8 + i * max(4, (height - 14) // 5)
        pygame.draw.line(
            surface, (238, 224, 170), (x - ancho // 2 - 2, sy), (x - ancho // 2, sy - 3), 1
        )
        pygame.draw.line(
            surface, (238, 224, 170), (x + ancho // 2 + 2, sy), (x + ancho // 2, sy - 3), 1
        )

    if height > 40:
        graphics.draw_midpoint_circle(surface, (240, 96, 120), (x, top - 2), 3)
        graphics.draw_midpoint_circle(surface, (255, 214, 120), (x, top - 2), 1)
    del palette


def _rock(
    surface: pygame.Surface,
    x: int,
    base_y: int,
    width: int,
    color: tuple[int, int, int],
    shadow: tuple[int, int, int],
    seed: int = 0,
) -> None:
    """Roca irregular construida con polígonos y una cara iluminada."""
    rng = random.Random(seed + x)
    height = max(8, width // 2)
    points = [(x - width // 2, base_y)]
    for i in range(5):
        px = x - width // 2 + (i + 1) * width // 6
        py = base_y - rng.randint(height // 3, height)
        points.append((px, py))
    points.append((x + width // 2, base_y))
    pygame.draw.polygon(surface, shadow, points)
    pygame.draw.polygon(
        surface,
        color,
        [(px + 1, py + 2) for px, py in points[:-1]] + [(x, base_y - 2)],
    )


class Level:
    """Nivel del bioma cargado desde JSON, con arte por capas y colisiones."""

    def __init__(self, index: int = 0) -> None:
        data = load_level_data(index)
        self.index = index
        self.data = data
        self.id = data["id"]
        self.name = data["name"]
        self.subtitle = data["subtitle"]
        self.biome = data["biome"]
        self.width = data["width"]
        self.height = data["height"]
        self.ground_top = data["ground_top"]
        self.palette = data["palette"]
        self.background_path = str(data.get("background", ""))
        self.bounds = pygame.Rect(0, 0, self.width, self.height)
        self.player_spawn = (int(data["player_spawn"][0]), int(data["player_spawn"][1]))
        self.companion_spawn = (
            int(data["companion_spawn"][0]),
            int(data["companion_spawn"][1]),
        )
        self.goal_rect = pygame.Rect(*data["goal_rect"])

        self.platforms: list[pygame.Rect] = [
            pygame.Rect(*rect) for rect in data["platforms"]
        ]
        self.bridges = [pygame.Rect(*rect) for rect in data["bridges"]]
        self.crates = [pygame.Rect(*rect) for rect in data["crates"]]
        self.hazard_rects = [pygame.Rect(*rect) for rect in data["hazards"]]
        self.checkpoint_positions = list(data["checkpoints"])
        self.collectible_specs = [dict(item) for item in data["collectibles"]]
        self.enemy_specs = [
            (item["x"], item["y"], item["patrol"], item["kind"])
            for item in data["enemies"]
        ]

        self.moving_platforms = [
            MovingPlatform(
                item["rect"],
                axis=item["axis"],
                travel=item["range"],
                speed=item["speed"],
            )
            for item in data["moving_platforms"]
        ]

        # Las cajas y puentes también son superficies sólidas.
        self.platforms.extend(self.crates)
        self.platforms.extend(self.bridges)

        self._sky = self._build_sky_layer()
        self._sea = (
            self._build_sea_layer()
            if self.biome in ("pacifico", "amazonas")
            else None
        )
        self._jungle = self._build_jungle_layer()
        self._near = self._build_near_layer()
        self._foreground = self._build_foreground_layer()
        self._stage_background = self._build_stage_background()
        self._platform_sprites: list[Platform] = [
            (rect, self._build_platform_sprite(rect, self._kind_of(rect)))
            for rect in self.platforms
        ]
        self._hazard_sprites = [
            (rect, self._build_hazard_sprite(rect)) for rect in self.hazard_rects
        ]
        self._goal_arch = self._build_goal_arch()
        self._goal_energy = self._build_goal_energy()

    # ------------------------------------------------------------------
    # Construcción del arte
    # ------------------------------------------------------------------
    def _build_stage_background(self) -> LevelBackground | None:
        """Carga el fondo ilustrado; ``None`` activa el arte procedural."""
        surface = load_stage_background(
            self.background_path,
            (self.width, self.height),
        )
        if surface is None:
            return None
        return LevelBackground.from_image(surface, parallax=1.0)

    def _kind_of(self, rect: pygame.Rect) -> str:
        if any(rect is c or rect == c for c in self.crates):
            return "crate"
        if any(rect is b or rect == b for b in self.bridges):
            return "bridge"
        return "stone"

    def _build_sky_layer(self) -> pygame.Surface:
        width = 1400
        surf = pygame.Surface((width, self.height))
        top = self.palette["sky_top"]
        bottom = self.palette["sky_bottom"]
        for y in range(self.height):
            t = y / max(1, self.height - 1)
            color = (
                int(top[0] + (bottom[0] - top[0]) * t),
                int(top[1] + (bottom[1] - top[1]) * t),
                int(top[2] + (bottom[2] - top[2]) * t),
            )
            pygame.draw.line(surf, color, (0, y), (width, y))

        # Sol con halo.
        glow = pygame.Surface((260, 260), pygame.SRCALPHA)
        for radius in range(120, 20, -14):
            alpha = max(0, int(10 + (120 - radius) * 0.5))
            pygame.draw.circle(glow, (*self.palette["sun"], alpha), (130, 130), radius)
        surf.blit(glow, (1010, -30), special_flags=pygame.BLEND_RGBA_ADD)
        graphics.draw_midpoint_circle(surf, self.palette["sun"], (1140, 100), 56)
        for r in range(56, 40, -3):
            graphics.draw_midpoint_circle(surf, self.palette["sun_core"], (1140, 100), r)

        for cx, cy, scale in (
            (150, 90, 1.35),
            (470, 62, 1.0),
            (760, 120, 0.85),
            (980, 54, 0.9),
            (1290, 110, 1.1),
        ):
            _cloud(surf, cx, cy, scale, (250, 252, 248))
            _cloud(surf, cx + 6, cy + 4, scale * 0.85, (226, 240, 246))

        # Aves.
        for bx, by in ((600, 120), (640, 104), (672, 128), (900, 80)):
            graphics.draw_bezier_curve(
                surf, (40, 52, 64), (bx - 8, by), (bx, by - 5), (bx + 8, by), steps=6
            )

        # Montañas lejanas.
        mountain_far = self.palette["mountain_far"]
        mountain = self.palette["mountain"]
        horizon = 300
        far_pts = [(0, horizon)]
        for i in range(9):
            px = i * width / 8
            far_pts.append((int(px), horizon - 40 - ((i * 53) % 70)))
        far_pts.extend([(width, horizon), (width, self.height), (0, self.height)])
        pygame.draw.polygon(surf, mountain_far, far_pts)

        near_pts = [(0, horizon + 10)]
        for i in range(7):
            px = i * width / 6
            near_pts.append((int(px), horizon - 10 - ((i * 37) % 52)))
        near_pts.extend([(width, horizon + 10), (width, self.height), (0, self.height)])
        pygame.draw.polygon(surf, mountain, near_pts)
        pygame.draw.polygon(
            surf,
            _shade(mountain, 0.12),
            [(0, horizon + 6), (280, horizon - 26), (520, horizon + 4)],
        )

        if self.biome == "paramo":
            for i in range(5):
                px = 90 + i * 210
                py = horizon - 66 - (i * 17) % 40
                pygame.draw.polygon(
                    surf,
                    (244, 250, 255),
                    [(px - 26, py + 16), (px, py - 12), (px + 26, py + 16)],
                )

        # Bruma de horizonte.
        haze = pygame.Surface((width, 70), pygame.SRCALPHA)
        haze.fill((*_shade(self.palette["sky_bottom"], 0.25), 90))
        surf.blit(haze, (0, horizon - 40))
        return surf

    def _build_sea_layer(self) -> pygame.Surface:
        width = 1800
        surf = pygame.Surface((width, self.height), pygame.SRCALPHA)
        water = self.palette["water"]
        foam = self.palette["water_foam"]
        top = 296

        for y in range(top, self.height):
            t = (y - top) / max(1, self.height - top)
            color = (
                int(water[0] + (foam[0] - water[0]) * t * 0.55),
                int(water[1] + (foam[1] - water[1]) * t * 0.55),
                int(water[2] + (foam[2] - water[2]) * t * 0.55),
            )
            pygame.draw.line(surf, (*color, 235), (0, y), (width, y))

        for i in range(9):
            y = top + 14 + i * 16
            amps = 3 + (i % 3)
            points = graphics.quadratic_bezier(
                (0, y),
                (width // 2, y - amps * 2),
                (width, y + amps),
                steps=18,
            )
            for a, b in zip(points, points[1:]):
                graphics.draw_bresenham_line(
                    surf, (*foam, 120 - i * 8), a, b, step=2
                )

        if self.biome == "pacifico":
            # Isla lejana con palmeras.
            pygame.draw.ellipse(surf, (232, 214, 168), (1250, top - 12, 190, 30))
            _palm(surf, 1300, top + 4, 62, self.palette, seed=7)
            _palm(surf, 1352, top + 6, 52, self.palette, seed=11)

            # Velero.
            pygame.draw.polygon(
                surf, (248, 250, 244), [(770, top - 46), (770, top - 4), (806, top - 4)]
            )
            pygame.draw.polygon(
                surf, (232, 238, 240), [(774, top - 40), (774, top - 6), (750, top - 6)]
            )
            pygame.draw.rect(surf, (110, 74, 48), (748, top - 2, 62, 8), border_radius=3)

            # Rocas costeras.
            for rx, ry, rw, rh in ((1630, top + 24, 80, 34), (1720, top + 40, 54, 24)):
                pygame.draw.ellipse(surf, (96, 100, 104), (rx, ry, rw, rh))
                pygame.draw.ellipse(surf, (136, 142, 146), (rx + 8, ry + 4, rw - 24, rh - 12))
        else:
            # Orilla selvática: troncos y lianas sobre el río.
            for x in (220, 640, 1040, 1450, 1690):
                pygame.draw.rect(surf, (52, 38, 26), (x, top - 18, 16, 42), border_radius=4)
                pygame.draw.ellipse(
                    surf, (24, 72, 44), (x - 34, top - 30, 90, 26)
                )
                for j in range(3):
                    pts = graphics.quadratic_bezier(
                        (x + 4 + j * 4, top - 6),
                        (x + 14 + j * 4, top + 18),
                        (x + 6 + j * 4, top + 30),
                        steps=6,
                    )
                    for a, b in zip(pts, pts[1:]):
                        graphics.draw_bresenham_line(surf, (34, 96, 56), a, b)
        return surf

    def _build_jungle_layer(self) -> pygame.Surface:
        width = 2600
        surf = pygame.Surface((width, self.height), pygame.SRCALPHA)
        dark = self.palette["foliage_dark"]
        piedra = self.palette["platform_dark"]
        piedra_clara = self.palette["platform_body"]

        if self.biome == "tatacoa":
            # Mesetas y cañones rojizos al fondo.
            for i in range(5):
                x = 120 + i * 520
                alto = 300 + (i * 37) % 46
                pygame.draw.polygon(
                    surf,
                    _shade(self.palette["mountain"], 0.10),
                    [(x, 402), (x + 50, alto), (x + 130, alto), (x + 210, 402)],
                )
                pygame.draw.polygon(
                    surf,
                    _shade(self.palette["mountain"], -0.12),
                    [(x + 130, alto), (x + 210, 402), (x + 156, 402)],
                )
                pygame.draw.polygon(
                    surf,
                    _shade(self.palette["mountain"], 0.22),
                    [(x + 70, alto + 16), (x + 50, alto), (x + 130, alto), (x + 146, alto + 16)],
                )
        else:
            # Colinas de vegetación (costa, selva y páramo).
            points = [(0, self.height)]
            for i in range(11):
                px = i * width / 10
                points.append((int(px), 330 + ((i * 41) % 46)))
            points.extend([(width, self.height)])
            pygame.draw.polygon(surf, dark, points)
            pygame.draw.polygon(
                surf,
                _shade(dark, 0.10),
                [(x, y + 8) for x, y in points[:-1]]
                + [(width, self.height), (0, self.height)],
            )

        if self.biome in ("pacifico", "amazonas"):
            for i in range(9):
                _bush(
                    surf,
                    120 + i * 290,
                    392,
                    46,
                    self.palette,
                    seed=i * 13,
                )
            for i, x in enumerate((90, 430, 880, 1420, 1980, 2420)):
                _palm(surf, x, 402, 150 + (i * 27) % 70, self.palette, seed=i * 5)
            _ruin_arch(surf, 690, 396, 240, 190, self.palette)
            _ruin_arch(surf, 1760, 398, 210, 160, self.palette)
            for fx, fy in ((250, 380), (1160, 388), (1620, 382), (2280, 386)):
                _flower(surf, fx, fy, 7, (236, 82, 62))
            for fx, fy in ((340, 372), (1500, 390), (2100, 374)):
                _flower(surf, fx, fy, 6, (255, 176, 72))
        elif self.biome == "paramo":
            for i, x in enumerate((110, 380, 640, 980, 1280, 1640, 1950, 2280, 2500)):
                _frailejon(
                    surf,
                    x,
                    400,
                    58 + (i * 19) % 46,
                    self.palette,
                    seed=i * 7,
                )
            _ruin_arch(surf, 1180, 398, 220, 150, self.palette)
            _ruin_arch(surf, 2080, 400, 180, 132, self.palette)
            for i, x in enumerate((220, 760, 1480, 1840, 2400)):
                _rock(
                    surf,
                    x,
                    402,
                    44 + (i * 11) % 26,
                    _shade(piedra_clara, 0.10),
                    piedra,
                    seed=i * 3,
                )
            for fx, fy in ((330, 384), (1420, 390), (2200, 386)):
                _flower(surf, fx, fy, 6, (236, 214, 120))
        else:  # tatacoa
            _ruin_arch(surf, 690, 398, 250, 180, self.palette)
            _ruin_arch(surf, 1980, 400, 220, 154, self.palette)
            for i, x in enumerate((280, 560, 950, 1320, 1720, 2140, 2440)):
                _cactus(
                    surf,
                    x,
                    404,
                    62 + (i * 23) % 54,
                    self.palette,
                    seed=i * 9,
                )
            for i, x in enumerate((420, 1120, 1580, 2320)):
                _rock(
                    surf,
                    x,
                    404,
                    52 + (i * 17) % 30,
                    _shade(self.palette["mountain"], 0.14),
                    self.palette["mountain"],
                    seed=i * 5,
                )
            for fx, fy in ((620, 388), (1450, 392), (2260, 390)):
                _flower(surf, fx, fy, 5, (236, 96, 92))
        return surf

    def _build_near_layer(self) -> pygame.Surface:
        width = 2900
        surf = pygame.Surface((width, self.height), pygame.SRCALPHA)
        mid = self.palette["foliage_mid"]
        piedra = self.palette["platform_dark"]
        piedra_clara = self.palette["platform_body"]

        if self.biome in ("pacifico", "amazonas"):
            for i in range(13):
                x = 60 + i * 220
                _bush(surf, x, 430, 40, self.palette, seed=i * 29)
            for i in range(6):
                x = 300 + i * 480
                pygame.draw.rect(surf, self.palette["platform_edge"], (x, 250, 14, 200))
                _bush(surf, x + 8, 300, 34, self.palette, seed=i * 17)
            pygame.draw.polygon(
                surf,
                _shade(mid, -0.25),
                [(0, self.height), (0, 360), (width, 352), (width, self.height)],
            )
        elif self.biome == "paramo":
            for i in range(10):
                x = 80 + i * 290
                _frailejon(
                    surf,
                    x,
                    438,
                    44 + (i * 13) % 30,
                    self.palette,
                    seed=i * 11,
                )
                _rock(
                    surf,
                    x + 90,
                    438,
                    40 + (i * 7) % 20,
                    _shade(piedra_clara, 0.08),
                    piedra,
                    seed=i * 13,
                )
        else:
            for i in range(11):
                x = 70 + i * 270
                _cactus(
                    surf,
                    x,
                    440,
                    40 + (i * 17) % 34,
                    self.palette,
                    seed=i * 15,
                )
                _rock(
                    surf,
                    x + 120,
                    442,
                    46 + (i * 9) % 26,
                    _shade(self.palette["mountain"], 0.16),
                    self.palette["mountain"],
                    seed=i * 17,
                )
        return surf

    def _build_foreground_layer(self) -> pygame.Surface:
        width = self.width
        surf = pygame.Surface((width, self.height), pygame.SRCALPHA)
        if self.biome == "tatacoa":
            dark = self.palette["platform_dark"]
        else:
            dark = self.palette["foliage_dark"]
        for i in range(max(3, width // 520)):
            x = 90 + i * 520
            for j in range(3):
                pts = graphics.quadratic_bezier(
                    (x + j * 18, self.height),
                    (x + j * 18 + 30, self.height - 80),
                    (x + j * 18 + 68, self.height - 66),
                    steps=8,
                )
                for a, b in zip(pts, pts[1:]):
                    graphics.draw_bresenham_line(
                        surf, (*dark, 235), a, b
                    )
                pygame.draw.ellipse(
                    surf, (*dark, 220), (x + j * 18 + 42, self.height - 88, 48, 26)
                )
        return surf

    def _build_platform_sprite(self, rect: pygame.Rect, kind: str) -> pygame.Surface:
        pad_top = 12
        pad_bottom = 44
        surf = pygame.Surface(
            (max(4, rect.width), rect.height + pad_top + pad_bottom),
            pygame.SRCALPHA,
        )
        if kind == "crate":
            self._paint_crate(surf, pad_top)
        elif kind == "bridge":
            self._paint_bridge(surf, pad_top)
        else:
            self._paint_stone(surf, pad_top, rect)
        return surf

    def _paint_crate(self, surf: pygame.Surface, y: int) -> None:
        w, h = surf.get_size()
        h -= 44
        pygame.draw.rect(surf, (176, 118, 66), (0, y, w, h), border_radius=5)
        pygame.draw.rect(surf, (120, 74, 38), (0, y, w, h), 4, border_radius=5)
        pygame.draw.rect(surf, (204, 148, 88), (4, y + 4, w - 8, 5))
        for i in range(1, 3):
            pygame.draw.line(
                surf, (140, 92, 48), (0, y + i * h // 3), (w, y + i * h // 3), 3
            )
        graphics.draw_bresenham_line(
            surf, (120, 74, 38), (5, y + 5), (w - 5, y + h - 5)
        )
        graphics.draw_bresenham_line(
            surf, (120, 74, 38), (w - 5, y + 5), (5, y + h - 5)
        )
        for cx in (5, w - 11):
            for cy in (y + 4, y + h - 12):
                pygame.draw.rect(surf, (88, 90, 96), (cx, cy, 7, 7))

    def _paint_bridge(self, surf: pygame.Surface, y: int) -> None:
        w, h = surf.get_size()
        h = max(18, h - 44)
        pygame.draw.rect(surf, (132, 88, 48), (0, y, w, h), border_radius=4)
        for x in range(2, w, 12):
            pygame.draw.line(surf, (96, 60, 32), (x, y + 2), (x, y + h - 2), 2)
        for x in (3, w - 5):
            pygame.draw.rect(surf, (86, 56, 30), (x, y - 10, 4, h + 12))
        rope = graphics.quadratic_bezier(
            (0, y - 6), (w // 2, y + 6), (w, y - 6), steps=10
        )
        for a, b in zip(rope, rope[1:]):
            graphics.draw_bresenham_line(surf, (210, 184, 120), a, b)

    def _paint_stone(
        self, surf: pygame.Surface, y: int, rect: pygame.Rect
    ) -> None:
        w = surf.get_width()
        h = rect.height + 44
        body = self.palette["platform_body"]
        dark = self.palette["platform_dark"]
        edge = self.palette["platform_edge"]
        grass = self.palette["platform_top"]
        grass_dark = self.palette["platform_top_dark"]

        pygame.draw.rect(surf, body, (0, y, w, h), border_radius=4)
        pygame.draw.rect(surf, edge, (0, y, w, h), 3, border_radius=4)

        # Bloques de piedra con juntas.
        rng = random.Random(rect.x * 31 + rect.y)
        row_h = 20
        for row in range(y + 6, y + h - 6, row_h):
            offset = 0 if (row // row_h) % 2 == 0 else 16
            for bx in range(-offset, w, 32):
                pygame.draw.rect(
                    surf,
                    dark,
                    (bx, row, min(32, w - bx), min(row_h, y + h - row - 4)),
                    1,
                    border_radius=2,
                )
                pygame.draw.line(
                    surf,
                    _shade(body, 0.08),
                    (max(0, bx + 3), row + 3),
                    (max(0, bx + 3), row + min(row_h, y + h - row - 4) - 3),
                    1,
                )
            pygame.draw.line(surf, _shade(body, -0.14), (0, row), (w, row), 1)

        # Musgo y pasto superior.
        pygame.draw.rect(surf, grass, (0, y, w, 11), border_radius=3)
        pygame.draw.rect(surf, grass_dark, (0, y + 9, w, 4))
        for gx in range(2, w, 6):
            alto = 3 + rng.randint(0, 4)
            graphics.draw_bresenham_line(
                surf,
                grass if (gx // 6) % 2 == 0 else grass_dark,
                (gx, y + 1),
                (gx + rng.randint(-2, 2), y - alto),
            )
        for mx in range(0, w, 18):
            pygame.draw.ellipse(
                surf,
                _shade(grass_dark, -0.08),
                (mx, y + 10, 14, 7),
            )

        # Enredaderas colgantes.
        for i in range(max(1, w // 90)):
            vx = 10 + i * 90 + rng.randint(-8, 8)
            length = rng.randint(16, 40)
            pts = graphics.quadratic_bezier(
                (vx, y + 12), (vx + 6, y + 12 + length // 2), (vx - 2, y + 12 + length), steps=8
            )
            for a, b in zip(pts, pts[1:]):
                graphics.draw_bresenham_line(surf, grass_dark, a, b)
            for j in range(2, len(pts), 3):
                lx, ly = pts[j]
                pygame.draw.ellipse(surf, grass, (lx - 3, ly, 7, 4))

    def _build_hazard_sprite(self, rect: pygame.Rect) -> pygame.Surface:
        surf = pygame.Surface((rect.width, rect.height + 10), pygame.SRCALPHA)
        for i in range(0, rect.width, 12):
            pygame.draw.polygon(
                surf,
                (198, 204, 214),
                [(i, rect.height + 8), (i + 6, 0), (i + 12, rect.height + 8)],
            )
            pygame.draw.polygon(
                surf,
                (118, 122, 132),
                [(i + 6, 0), (i + 12, rect.height + 8), (i + 7, rect.height + 8)],
            )
        pygame.draw.rect(surf, (74, 70, 78), (0, rect.height + 4, rect.width, 7))
        return surf

    def _build_goal_arch(self) -> pygame.Surface:
        """Marco de piedra ancestral del portal; es solo decoración visual."""
        ancho = self.goal_rect.width + 56
        alto = self.goal_rect.height + 44
        surf = pygame.Surface((ancho, alto), pygame.SRCALPHA)
        stone = self.palette["ruin_stone"]
        shadow = self.palette["ruin_shadow"]
        moss = self.palette["foliage_mid"]

        # Sombra, escalones y sillares laterales.
        pygame.draw.rect(surf, (20, 24, 24, 100), (5, 10, ancho - 4, alto - 5), border_radius=8)
        pygame.draw.rect(surf, shadow, (7, alto - 15, ancho - 14, 13), border_radius=4)
        pygame.draw.rect(surf, _shade(stone, -0.08), (12, alto - 18, ancho - 24, 9), border_radius=3)

        pilares = (pygame.Rect(0, 24, 25, alto - 34), pygame.Rect(ancho - 25, 24, 25, alto - 34))
        for pilar in pilares:
            pygame.draw.rect(surf, shadow, pilar.inflate(4, 2), border_radius=4)
            for y in range(pilar.y, pilar.bottom, 19):
                bloque = pygame.Rect(pilar.x + 2, y + 1, pilar.width - 4, min(17, pilar.bottom - y - 1))
                pygame.draw.rect(surf, stone, bloque, border_radius=2)
                pygame.draw.rect(surf, _shade(stone, -0.24), bloque, 2, border_radius=2)
                pygame.draw.line(surf, _shade(stone, 0.22), (bloque.x + 3, bloque.y + 3), (bloque.right - 4, bloque.y + 3), 1)
                if (y // 19) % 2 == 0:
                    centro = bloque.center
                    pygame.draw.polygon(
                        surf,
                        shadow,
                        [(centro[0], centro[1] - 4), (centro[0] + 4, centro[1]), (centro[0], centro[1] + 4), (centro[0] - 4, centro[1])],
                        1,
                    )
            pygame.draw.rect(surf, _shade(stone, 0.12), (pilar.x - 2, pilar.y - 4, pilar.width + 4, 8), border_radius=3)
            pygame.draw.rect(surf, shadow, (pilar.x - 2, pilar.y - 4, pilar.width + 4, 8), 1, border_radius=3)

        # Dintel tallado y corona dorada.
        dintel = pygame.Rect(0, 4, ancho, 28)
        pygame.draw.rect(surf, shadow, dintel.move(0, 3), border_radius=6)
        pygame.draw.rect(surf, stone, dintel, border_radius=5)
        pygame.draw.rect(surf, _shade(stone, -0.28), dintel, 3, border_radius=5)
        pygame.draw.rect(surf, _shade(stone, 0.18), (6, 9, ancho - 12, 5), border_radius=2)
        for x in range(16, ancho - 10, 18):
            pygame.draw.rect(surf, shadow, (x, 17, 10, 8), 1, border_radius=2)
            pygame.draw.circle(surf, (222, 188, 96), (x + 5, 21), 2)

        centro_x = ancho // 2
        pygame.draw.polygon(
            surf,
            shadow,
            [(centro_x, -1), (centro_x + 13, 7), (centro_x, 18), (centro_x - 13, 7)],
        )
        pygame.draw.polygon(
            surf,
            (255, 211, 96),
            [(centro_x, 1), (centro_x + 9, 7), (centro_x, 14), (centro_x - 9, 7)],
        )
        pygame.draw.circle(surf, (222, 255, 238), (centro_x, 7), 3)

        for x, y in ((4, 34), (ancho - 20, 42), (9, alto - 34), (ancho - 27, alto - 42)):
            pygame.draw.ellipse(surf, moss, (x - 5, y, 15, 7))
            pygame.draw.ellipse(surf, _shade(moss, 0.16), (x, y - 4, 11, 6))
        return surf

    def _build_goal_energy(self) -> pygame.Surface:
        """Campo de energía precalculado, con bóveda y degradado turquesa."""
        ancho, alto = self.goal_rect.size
        surf = pygame.Surface((ancho, alto), pygame.SRCALPHA)
        for y in range(alto):
            t = y / max(1, alto - 1)
            color = (
                int(40 + 30 * t),
                int(214 - 54 * t),
                int(224 - 30 * t),
                int(178 + 48 * t),
            )
            pygame.draw.line(surf, color, (0, y), (ancho, y))
        for x in range(ancho):
            distancia = abs(x - ancho / 2) / max(1.0, ancho / 2)
            brillo = int(80 * (1.0 - distancia))
            pygame.draw.line(surf, (154, 255, 239, brillo), (x, 8), (x, alto))

        mascara = pygame.Surface((ancho, alto), pygame.SRCALPHA)
        pygame.draw.ellipse(mascara, (255, 255, 255, 255), (0, 0, ancho, 28))
        pygame.draw.rect(mascara, (255, 255, 255, 255), (0, 14, ancho, alto - 14))
        surf.blit(mascara, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        pygame.draw.arc(surf, (208, 255, 246, 230), (1, 1, ancho - 2, 28), 0.0, math.pi, 2)
        return surf

    # ------------------------------------------------------------------
    # Dibujo
    # ------------------------------------------------------------------
    @staticmethod
    def _blit_layer(
        target: pygame.Surface,
        layer: pygame.Surface,
        offset_x: float,
    ) -> None:
        width = layer.get_width()
        target_w = target.get_width()
        start = int(offset_x) % width
        x = -start
        while x < target_w:
            target.blit(layer, (x, 0))
            x += width

    def draw_background(self, surface: pygame.Surface, camera: object) -> None:
        camera_x = camera.x  # type: ignore[attr-defined]
        if self._stage_background is not None:
            # Una sola imagen que acompaña a la cámara 1:1. No hay paralaje
            # real todavía; la estructura de capas queda lista para añadirlo.
            self._stage_background.draw(surface, camera_x)
            return

        # Fondo alternativo procedural si falta la imagen o falla su carga.
        self._blit_layer(surface, self._sky, camera_x * 0.10)
        if self._sea is not None:
            self._blit_layer(surface, self._sea, camera_x * 0.30)
        self._blit_layer(surface, self._jungle, camera_x * 0.58)
        self._blit_layer(surface, self._near, camera_x * 0.82)

    def draw_foreground(self, surface: pygame.Surface, camera: object) -> None:
        if self._stage_background is not None:
            # La ilustración ya incluye vegetación de primer plano.
            return
        camera_x = camera.x  # type: ignore[attr-defined]
        self._blit_layer(surface, self._foreground, camera_x * 1.12)

    def draw_platforms(self, surface: pygame.Surface, camera: object) -> None:
        for rect, sprite in self._platform_sprites:
            if not camera.visible(rect, margin=140):  # type: ignore[attr-defined]
                continue
            screen = camera.apply(rect)  # type: ignore[attr-defined]
            surface.blit(sprite, (screen.x, screen.y - 12))

        for moving in self.moving_platforms:
            moving.draw(surface, camera)

        for rect, sprite in self._hazard_sprites:
            if not camera.visible(rect, margin=80):  # type: ignore[attr-defined]
                continue
            screen = camera.apply(rect)  # type: ignore[attr-defined]
            surface.blit(sprite, (screen.x, screen.y - 8))

    def draw_goal(
        self, surface: pygame.Surface, camera: object, time: float
    ) -> None:
        """Portal animado; ``goal_rect`` y su activación no cambian."""
        if not camera.visible(self.goal_rect, margin=140):  # type: ignore[attr-defined]
            return
        r = camera.apply(self.goal_rect)  # type: ignore[attr-defined]
        pulse = 0.5 + 0.5 * math.sin(time * 3.4)

        # Núcleo de energía, partículas ascendentes y vetas que giran.
        self._goal_energy.set_alpha(int(176 + 64 * pulse))
        surface.blit(self._goal_energy, r.topleft)

        for indice in range(8):
            fase = (time * (0.24 + indice * 0.008) + indice / 8.0) % 1.0
            px = r.centerx + int(math.sin(time * 1.8 + indice * 1.7) * (r.width * 0.38))
            py = r.bottom - 6 - int(fase * (r.height + 22))
            radio = 1 + (indice % 2)
            color = (222, 255, 222) if indice % 3 else (255, 226, 130)
            pygame.draw.circle(surface, color, (px, py), radio)

        for indice in range(3):
            anillo = pygame.Rect(
                r.x - 3,
                r.y + 18 + indice * max(14, (r.height - 30) // 3),
                r.width + 6,
                18,
            )
            inicio = time * (1.6 + indice * 0.3) + indice * 1.8
            pygame.draw.arc(
                surface,
                (146, 255, 232),
                anillo,
                inicio,
                inicio + math.pi * 1.25,
                2,
            )

        # La piedra queda por delante del campo y oculta sus bordes.
        surface.blit(self._goal_arch, (r.x - 28, r.y - 30))

        # Anillo final de energía dentro de la abertura.
        pygame.draw.arc(
            surface,
            (212, 255, 245),
            (r.x + 1, r.y + 1, r.width - 2, 27),
            0.0,
            math.pi,
            2,
        )
        for indice in range(2):
            centro_y = r.y + 31 + int((time * 30 + indice * 38) % max(24, r.height - 24))
            pygame.draw.line(
                surface,
                (160, 255, 238),
                (r.x + 8, centro_y),
                (r.right - 8, centro_y - 3),
                1,
            )

    def draw_ambient(
        self, surface: pygame.Surface, camera: object, time: float
    ) -> None:
        """Partículas ambientales baratas y deterministas, sin efecto jugable."""
        ancho, alto = surface.get_size()
        camera_x = camera.x  # type: ignore[attr-defined]
        cantidad = 14 if self.biome != "paramo" else 18
        for indice in range(cantidad):
            velocidad_x = 9 + (indice * 7) % 18
            velocidad_y = 8 + (indice * 5) % 17
            recorrido_y = max(80, alto - 150)
            if self.biome == "tatacoa":
                x = int(indice * 149 - camera_x * 0.06 - time * velocidad_x) % (ancho + 70) - 35
                y = alto - 50 - int(indice * 61 + time * velocidad_y) % recorrido_y
                pygame.draw.line(
                    surface,
                    (255, 194, 112),
                    (x, y),
                    (x + 1, y - 3 - indice % 3),
                    1,
                )
                continue

            x = int(indice * 157 + time * velocidad_x - camera_x * 0.05) % (ancho + 70) - 35
            y = 70 + int(indice * 67 + time * velocidad_y) % recorrido_y
            x += int(math.sin(time * 1.7 + indice) * 8)
            if self.biome == "paramo":
                radio = 1 + (indice % 5 == 0)
                pygame.draw.circle(surface, (230, 246, 250), (x, y), radio)
            elif self.biome == "amazonas":
                color = (198, 222, 94) if indice % 3 else (248, 209, 102)
                pygame.draw.polygon(
                    surface,
                    color,
                    [(x - 3, y), (x + 1, y - 2), (x + 4, y + 1), (x, y + 3)],
                )
            else:
                pygame.draw.line(
                    surface,
                    (224, 250, 250),
                    (x, y),
                    (x + 4 + indice % 3, y - 1),
                    1,
                )

    def draw_checkpoints(
        self,
        surface: pygame.Surface,
        camera: object,
        activated: set[int],
        time: float,
    ) -> None:
        for index, (x, y) in enumerate(self.checkpoint_positions):
            rect = pygame.Rect(x, y, 14, 52)
            if not camera.visible(rect, margin=60):  # type: ignore[attr-defined]
                continue
            r = camera.apply(rect)  # type: ignore[attr-defined]
            pygame.draw.rect(surface, (96, 70, 44), (r.x, r.y, 5, 52))
            activo = index in activated
            color = (255, 206, 90) if activo else (150, 154, 160)
            wave = math.sin(time * 6.0 + index) * 3
            pygame.draw.polygon(
                surface,
                color,
                [
                    (r.x + 5, r.y + 2),
                    (r.x + 34, r.y + 8 + wave),
                    (r.x + 5, r.y + 22),
                ],
            )
            if activo:
                graphics.draw_midpoint_circle(
                    surface, (255, 240, 180), (r.x + 2, r.y - 4), 4
                )


__all__ = [
    "Level",
    "MovingPlatform",
    "GROUND_TOP",
    "WIDTH",
    "HEIGHT",
    "GRASS",
    "GRASS_DARK",
    "DIRT",
    "DIRT_DARK",
    "DIRT_EDGE",
]
