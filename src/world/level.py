"""Escenario de prueba del prototipo: plataformas, fondo y apariciones."""

from __future__ import annotations

import pygame

WIDTH = 2600
HEIGHT = 450
GROUND_TOP = 388

# Plataformas sólidas: tramos de suelo y plataformas elevadas alcanzables.
PLATFORM_DATA = (
    (0, GROUND_TOP, 900, 62),
    (960, GROUND_TOP, 700, 62),
    (1720, GROUND_TOP, 880, 62),
    (280, 300, 170, 20),
    (520, 252, 150, 20),
    (790, 300, 150, 20),
    (1040, 292, 180, 20),
    (1270, 240, 160, 20),
    (1520, 300, 170, 20),
    (1800, 288, 180, 20),
    (2050, 232, 170, 20),
    (2300, 300, 200, 20),
)

PLAYER_SPAWN = (70, GROUND_TOP - 46)
COMPANION_SPAWN = (28, GROUND_TOP - 26)

# (x, y, radio de patrulla)
ENEMY_SPECS = (
    (620, GROUND_TOP - 30, 70),
    (1120, GROUND_TOP - 30, 80),
    (1330, 240 - 30, 40),
    (1850, GROUND_TOP - 30, 60),
    (2120, 232 - 30, 40),
)

GRASS = (88, 142, 72)
GRASS_DARK = (62, 108, 54)
DIRT = (96, 74, 54)
DIRT_DARK = (66, 50, 38)
DIRT_EDGE = (54, 42, 34)


class Level:
    """Escenario lineal con fondo pre-renderizado y plataformas sólidas."""

    def __init__(self) -> None:
        self.width = WIDTH
        self.height = HEIGHT
        self.bounds = pygame.Rect(0, 0, WIDTH, HEIGHT)
        self.platforms = [pygame.Rect(*data) for data in PLATFORM_DATA]
        self.player_spawn = PLAYER_SPAWN
        self.companion_spawn = COMPANION_SPAWN
        self.enemy_specs = ENEMY_SPECS
        self._background = self._build_background()

    def _build_background(self) -> pygame.Surface:
        fondo = pygame.Surface((WIDTH, HEIGHT))
        horizonte = 300

        for y in range(HEIGHT):
            t = y / HEIGHT
            color = (
                int(26 + 64 * t),
                int(46 + 86 * t),
                int(82 + 66 * t),
            )
            pygame.draw.line(fondo, color, (0, y), (WIDTH, y))

        # Sol y nubes.
        pygame.draw.circle(fondo, (255, 208, 132), (2140, 96), 52)
        pygame.draw.circle(fondo, (255, 236, 178), (2140, 96), 34)
        for cx, cy, ancho, alto in (
            (240, 74, 170, 30),
            (900, 112, 200, 34),
            (1480, 62, 150, 26),
            (2260, 140, 180, 30),
            (600, 40, 120, 22),
        ):
            pygame.draw.ellipse(
                fondo,
                (226, 234, 236),
                (cx - ancho // 2, cy - alto // 2, ancho, alto),
            )
            pygame.draw.ellipse(
                fondo,
                (206, 218, 222),
                (cx - ancho // 3, cy, ancho * 2 // 3, alto // 2),
            )

        # Montañas lejanas.
        pygame.draw.polygon(
            fondo,
            (46, 78, 82),
            [
                (0, horizonte),
                (180, 236),
                (360, horizonte),
                (520, 254),
                (700, horizonte),
                (980, 244),
                (1180, horizonte),
                (1420, 250),
                (1640, horizonte),
                (1880, 240),
                (2100, horizonte),
                (2340, 248),
                (2600, horizonte),
            ],
        )
        pygame.draw.rect(fondo, (38, 112, 128), (0, horizonte, WIDTH, 46))
        for y in range(horizonte + 6, horizonte + 46, 7):
            tono = (66, 148, 158) if (y // 7) % 2 else (50, 130, 144)
            pygame.draw.line(fondo, tono, (0, y), (WIDTH, y), 1)
        for x in range(40, WIDTH, 190):
            pygame.draw.line(
                fondo,
                (180, 226, 228),
                (x, horizonte + 20),
                (x + 44, horizonte + 20),
                2,
            )

        # Arena de la orilla.
        pygame.draw.rect(
            fondo, (198, 172, 124), (0, horizonte + 46, WIDTH, HEIGHT)
        )
        pygame.draw.rect(
            fondo, (176, 150, 106), (0, horizonte + 46, WIDTH, 6)
        )
        return fondo

    def draw_background(
        self, surface: pygame.Surface, camera: object
    ) -> None:
        area = pygame.Rect(
            camera.x, 0, surface.get_width(), surface.get_height()  # type: ignore[attr-defined]
        )
        surface.blit(self._background, (0, 0), area)

    def draw_platforms(
        self, surface: pygame.Surface, camera: object
    ) -> None:
        for rect in self.platforms:
            if not camera.visible(rect):  # type: ignore[attr-defined]
                continue
            r = camera.apply(rect)  # type: ignore[attr-defined]
            pygame.draw.rect(surface, DIRT, r)
            pygame.draw.rect(
                surface, DIRT_EDGE, (r.x, r.y + r.height - 5, r.width, 5)
            )
            pygame.draw.rect(surface, DIRT_DARK, (r.x, r.y + 10, r.width, 3))
            pygame.draw.rect(surface, GRASS, (r.x, r.y, r.width, 8))
            pygame.draw.rect(surface, GRASS_DARK, (r.x, r.y + 8, r.width, 3))

            for i in range(0, r.width, 24):
                tono = GRASS if (rect.x + i) % 2 == 0 else GRASS_DARK
                pygame.draw.line(
                    surface,
                    tono,
                    (r.x + i, r.y),
                    (r.x + i + 3, r.y - 4),
                    2,
                )
