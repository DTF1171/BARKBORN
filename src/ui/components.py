"""Componentes visuales reutilizables de BARKBORN.

Reúne paneles ilustrados, botones de madera/piedra, tarjetas de nivel e iconos.
Las superficies estáticas se pre-renderizan una sola vez; el dibujo por fotograma
solo aplica desplazamientos y estados de selección/hover.
"""

from __future__ import annotations

import math
from typing import Any, Mapping

import pygame

from ui import theme
from ui.text import render_text

# ---------------------------------------------------------------------------
# Paleta compartida
# ---------------------------------------------------------------------------
INK = (18, 14, 18)
GOLD = (255, 206, 74)
GOLD_LIGHT = (255, 238, 168)
GOLD_DARK = (166, 106, 22)
CREAM = (248, 242, 226)
MUTED = (196, 202, 204)
TEAL = (126, 224, 255)
RED = (228, 48, 62)
WOOD_DARK = (74, 42, 24)
WOOD = (128, 78, 42)
WOOD_LIGHT = (196, 132, 68)
STONE_DARK = (52, 58, 62)
STONE = (96, 104, 108)
STONE_LIGHT = (168, 176, 178)

_icon_cache: dict[tuple[Any, ...], pygame.Surface] = {}


# ---------------------------------------------------------------------------
# Iconos
# ---------------------------------------------------------------------------
def heart_icon(filled: bool = True, size: int = 20) -> pygame.Surface:
    """Corazón cartoon con contorno, relleno o vacío."""
    clave = ("heart", filled, size)
    if clave in _icon_cache:
        return _icon_cache[clave]

    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    s = size / 20.0
    color = RED if filled else (58, 60, 70)
    outline = INK if filled else (30, 32, 40)
    r = max(2, int(4.6 * s))
    left = (int(7 * s), int(6.5 * s))
    right = (int(13 * s), int(6.5 * s))
    body = [
        (int(2 * s), int(7 * s)),
        (int(18 * s), int(7 * s)),
        (int(10 * s), int(18 * s)),
    ]

    for centro in (left, right):
        pygame.draw.circle(surf, outline, centro, r + 2)
    pygame.draw.polygon(surf, outline, body)

    for centro in (left, right):
        pygame.draw.circle(surf, color, centro, r)
    pygame.draw.polygon(
        surf,
        color,
        [
            (int(2.6 * s), int(7 * s)),
            (int(17.4 * s), int(7 * s)),
            (int(10 * s), int(17 * s)),
        ],
    )
    if filled:
        pygame.draw.circle(
            surf, (255, 154, 154), (int(5 * s), int(4 * s)), max(1, int(1.7 * s))
        )
    _icon_cache[clave] = surf
    return surf


def skull_icon(size: int = 18) -> pygame.Surface:
    """Calavera blanca para el contador de enemigos."""
    clave = ("skull", size)
    if clave in _icon_cache:
        return _icon_cache[clave]

    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    s = size / 18.0
    cx, cy = size // 2, int(8 * s)
    r = max(3, int(7 * s))
    blanco = (238, 238, 232)
    pygame.draw.circle(surf, blanco, (cx, cy), r)
    pygame.draw.rect(
        surf,
        blanco,
        (cx - int(4.6 * s), cy + int(3 * s), int(9.2 * s), int(5.4 * s)),
        border_radius=2,
    )
    pygame.draw.circle(surf, (28, 26, 30), (cx - int(2.7 * s), cy - int(2 * s)), max(1, int(2 * s)))
    pygame.draw.circle(surf, (28, 26, 30), (cx + int(2.7 * s), cy - int(2 * s)), max(1, int(2 * s)))
    pygame.draw.polygon(
        surf,
        (28, 26, 30),
        [
            (cx, cy + int(1 * s)),
            (cx - int(1.3 * s), cy + int(3.4 * s)),
            (cx + int(1.3 * s), cy + int(3.4 * s)),
        ],
    )
    for i in range(3):
        x = cx - int(3 * s) + i * int(3 * s)
        pygame.draw.line(
            surf,
            (120, 120, 118),
            (x, cy + int(4 * s)),
            (x, cy + int(7 * s)),
            1,
        )
    _icon_cache[clave] = surf
    return surf


def coin_icon(size: int = 18) -> pygame.Surface:
    """Moneda dorada con brillo."""
    clave = ("coin", size)
    if clave in _icon_cache:
        return _icon_cache[clave]

    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    s = size / 18.0
    cx = cy = size // 2
    r = max(3, int(7 * s))
    pygame.draw.circle(surf, (168, 108, 20), (cx, cy), r + 1)
    pygame.draw.circle(surf, GOLD, (cx, cy), r)
    pygame.draw.circle(surf, (255, 236, 150), (cx, cy), max(2, r - 3), 2)
    pygame.draw.circle(
        surf,
        (255, 250, 220),
        (cx - int(2.4 * s), cy - int(2.4 * s)),
        max(1, int(1.6 * s)),
    )
    _icon_cache[clave] = surf
    return surf


def paw_icon(size: int = 18, color: tuple[int, int, int] = GOLD) -> pygame.Surface:
    """Huella de perro usada como marca de la marca BARKBORN."""
    clave = ("paw", size, color)
    if clave in _icon_cache:
        return _icon_cache[clave]

    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    s = size / 18.0
    cx, cy = size // 2, int(11 * s)
    pygame.draw.circle(surf, color, (cx, cy), max(2, int(3.6 * s)))
    for dx, dy in ((-5.4, -3.2), (-1.8, -6.4), (1.8, -6.4), (5.4, -3.2)):
        pygame.draw.circle(
            surf,
            color,
            (cx + int(dx * s), cy + int(dy * s)),
            max(1, int(2.1 * s)),
        )
    _icon_cache[clave] = surf
    return surf


def clock_icon(size: int = 16, color: tuple[int, int, int] = TEAL) -> pygame.Surface:
    """Reloj de bolsillo simplificado para el contador de tiempo."""
    clave = ("clock", size, color)
    if clave in _icon_cache:
        return _icon_cache[clave]

    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    centro = (size // 2, size // 2)
    r = max(4, size // 2 - 1)
    pygame.draw.circle(surf, color, centro, r, 2)
    pygame.draw.line(surf, color, centro, (centro[0], centro[1] - int(r * 0.55)), 2)
    pygame.draw.line(
        surf,
        color,
        centro,
        (centro[0] + int(r * 0.45), centro[1] + int(r * 0.25)),
        2,
    )
    _icon_cache[clave] = surf
    return surf


def bolt_icon(size: int = 14, color: tuple[int, int, int] = (255, 232, 120)) -> pygame.Surface:
    """Rayo para el estado de disparo rápido."""
    clave = ("bolt", size, color)
    if clave in _icon_cache:
        return _icon_cache[clave]

    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    s = size / 14.0
    pygame.draw.polygon(
        surf,
        color,
        [
            (int(8 * s), int(1 * s)),
            (int(3 * s), int(8 * s)),
            (int(6.5 * s), int(8 * s)),
            (int(5 * s), int(13 * s)),
            (int(11 * s), int(5.5 * s)),
            (int(7.5 * s), int(5.5 * s)),
        ],
    )
    _icon_cache[clave] = surf
    return surf


def keycap_surface(
    label: str,
    font: pygame.font.Font,
    *,
    pad_x: int = 9,
    height: int = 24,
    fill: tuple[int, int, int, int] = (10, 16, 22, 214),
    border: tuple[int, int, int, int] = (240, 238, 228, 96),
    color: tuple[int, int, int] = CREAM,
) -> pygame.Surface:
    """Chip de tecla/control con texto pre-renderizado."""
    texto = render_text(font, label, color)
    ancho = max(height, texto.get_width() + pad_x * 2)
    surf = pygame.Surface((ancho, height), pygame.SRCALPHA)
    pygame.draw.rect(surf, fill, surf.get_rect(), border_radius=7)
    pygame.draw.rect(surf, border, surf.get_rect(), 1, border_radius=7)
    surf.blit(texto, texto.get_rect(center=(ancho // 2, height // 2)))
    return surf


# ---------------------------------------------------------------------------
# Paneles
# ---------------------------------------------------------------------------
class Panel:
    """Panel ilustrado con sombra, doble borde y remaches dorados."""

    _PAD = 14

    def __init__(
        self,
        rect: pygame.Rect | tuple[int, int, int, int],
        *,
        fill: tuple[int, int, int, int] = (9, 17, 23, 220),
        border: tuple[int, int, int] = GOLD,
        radius: int = 16,
        shadow: bool = True,
    ) -> None:
        self.rect = pygame.Rect(rect)
        self.radius = radius
        self.surface = self._render(fill, border, radius, shadow)

    def _render(
        self,
        fill: tuple[int, int, int, int],
        border: tuple[int, int, int],
        radius: int,
        shadow: bool,
    ) -> pygame.Surface:
        pad = self._PAD
        ancho, alto = self.rect.size
        surf = pygame.Surface((ancho + pad * 2, alto + pad * 2), pygame.SRCALPHA)
        cuerpo = pygame.Rect(pad, pad, ancho, alto)

        if shadow:
            pygame.draw.rect(
                surf, (0, 0, 0, 118), cuerpo.move(2, 6), border_radius=radius + 2
            )
            pygame.draw.rect(
                surf, (0, 0, 0, 64), cuerpo.move(5, 10), border_radius=radius + 2
            )

        pygame.draw.rect(surf, fill, cuerpo, border_radius=radius)

        # Brillo superior suave.
        brillo = pygame.Surface((ancho, max(6, alto // 3)), pygame.SRCALPHA)
        for y in range(brillo.get_height()):
            alpha = int(30 * (1.0 - y / max(1, brillo.get_height())))
            pygame.draw.line(brillo, (255, 255, 255, alpha), (0, y), (ancho, y))
        surf.blit(brillo, (pad, pad + 2))

        pygame.draw.rect(surf, border, cuerpo, 2, border_radius=radius)
        pygame.draw.rect(
            surf,
            (0, 0, 0, 92),
            cuerpo.inflate(-7, -7),
            1,
            border_radius=max(2, radius - 4),
        )

        for cx, cy in (
            (cuerpo.left + 11, cuerpo.top + 11),
            (cuerpo.right - 11, cuerpo.top + 11),
            (cuerpo.left + 11, cuerpo.bottom - 11),
            (cuerpo.right - 11, cuerpo.bottom - 11),
        ):
            pygame.draw.circle(surf, GOLD_DARK, (cx, cy), 3)
            pygame.draw.circle(surf, GOLD_LIGHT, (cx - 1, cy - 1), 1)
        return surf

    def draw(
        self,
        surface: pygame.Surface,
        offset: tuple[int, int] = (0, 0),
    ) -> None:
        surface.blit(
            self.surface,
            (self.rect.x - self._PAD + offset[0], self.rect.y - self._PAD + offset[1]),
        )


# ---------------------------------------------------------------------------
# Botones
# ---------------------------------------------------------------------------
class Button:
    """Botón ilustrado con estados normal, hover y seleccionado."""

    def __init__(
        self,
        label: str,
        rect: pygame.Rect | tuple[int, int, int, int],
        font: pygame.font.Font,
        *,
        style: str = "wood",
        accent: tuple[int, int, int] = GOLD,
        enabled: bool = True,
    ) -> None:
        self.label = label
        self.rect = pygame.Rect(rect)
        self.font = font
        self.style = style
        self.accent = accent
        self.enabled = enabled
        self.hovered = False
        self.selected = False
        self._hover_t = 0.0
        self._normal = self._render("normal")
        self._hover = self._render("hover")
        self._selected = self._render("selected")

    def _render(self, state: str) -> pygame.Surface:
        ancho, alto = self.rect.size
        pad = 10
        surf = pygame.Surface((ancho + pad * 2, alto + pad * 2), pygame.SRCALPHA)
        cuerpo = pygame.Rect(pad, pad, ancho, alto)
        radio = max(6, alto // 2)

        pygame.draw.rect(surf, (0, 0, 0, 132), cuerpo.move(0, 4), border_radius=radio)

        if self.style == "stone":
            base = {
                "normal": STONE_DARK,
                "hover": (74, 82, 86),
                "selected": (96, 104, 108),
            }[state]
            claro = {
                "normal": (92, 100, 104),
                "hover": STONE_LIGHT,
                "selected": (206, 212, 212),
            }[state]
            oscuro = (34, 38, 42)
        else:
            base = {
                "normal": WOOD,
                "hover": (156, 98, 50),
                "selected": (182, 118, 60),
            }[state]
            claro = {
                "normal": WOOD_LIGHT,
                "hover": (228, 164, 92),
                "selected": (250, 196, 118),
            }[state]
            oscuro = WOOD_DARK

        pygame.draw.rect(surf, base, cuerpo, border_radius=radio)
        pygame.draw.rect(
            surf, claro, cuerpo.inflate(-4, -4), 2, border_radius=max(3, radio - 2)
        )

        # Vetas de madera o grietas de piedra.
        if self.style == "stone":
            pygame.draw.line(
                surf,
                oscuro,
                (cuerpo.left + 18, cuerpo.centery + 4),
                (cuerpo.right - 24, cuerpo.centery + 2),
                1,
            )
        else:
            for i in range(2):
                y = cuerpo.top + alto // 3 * (i + 1)
                pygame.draw.line(
                    surf, oscuro, (cuerpo.left + 16, y), (cuerpo.right - 16, y), 1
                )

        borde = self.accent if state == "selected" else (GOLD_DARK if state == "normal" else GOLD)
        pygame.draw.rect(surf, borde, cuerpo, 2, border_radius=radio)

        color = (255, 248, 226) if state != "hover" else (255, 255, 244)
        etiqueta = render_text(self.font, self.label, color)
        surf.blit(etiqueta, etiqueta.get_rect(center=(cuerpo.centerx + 4, cuerpo.centery)))

        if state == "selected":
            pygame.draw.polygon(
                surf,
                GOLD_LIGHT,
                [
                    (cuerpo.left + 12, cuerpo.centery - 5),
                    (cuerpo.left + 18, cuerpo.centery),
                    (cuerpo.left + 12, cuerpo.centery + 5),
                ],
            )
        return surf

    def hit(self, pos: tuple[int, int]) -> bool:
        return self.enabled and self.rect.collidepoint(pos)

    def set_hover(self, pos: tuple[int, int]) -> bool:
        self.hovered = self.hit(pos)
        return self.hovered

    def reset_hover(self) -> None:
        self.hovered = False
        self._hover_t = 0.0

    def update(self, dt: float) -> None:
        objetivo = 1.0 if (self.hovered or self.selected) else 0.0
        velocidad = min(1.0, max(0.0, dt) * 14.0)
        self._hover_t += (objetivo - self._hover_t) * velocidad

    def draw(self, surface: pygame.Surface, time: float = 0.0) -> None:
        if self.selected:
            imagen = self._selected
        elif self.hovered:
            imagen = self._hover
        else:
            imagen = self._normal

        desplazamiento = -round(2.5 * self._hover_t)
        if self.selected:
            desplazamiento -= 1 + int(round(math.sin(time * 5.0)))

        surface.blit(imagen, (self.rect.x - 10, self.rect.y - 10 + desplazamiento))


# ---------------------------------------------------------------------------
# Tarjetas de nivel
# ---------------------------------------------------------------------------
class LevelCard:
    """Tarjeta ilustrada de un bioma con miniatura, textos y selección."""

    def __init__(
        self,
        meta: Mapping[str, Any],
        rect: pygame.Rect | tuple[int, int, int, int],
        fonts: Mapping[str, pygame.font.Font],
        thumbnail: pygame.Surface | None,
        *,
        accent: tuple[int, int, int] = GOLD,
        dark: tuple[int, int, int] = (24, 78, 96),
    ) -> None:
        self.meta = dict(meta)
        self.rect = pygame.Rect(rect)
        self.accent = accent
        self.dark = dark
        self.thumbnail = thumbnail
        self.selected = False
        self.hovered = False
        self._hover_t = 0.0
        self._base = self._render_base(fonts)

    def _render_base(self, fonts: Mapping[str, pygame.font.Font]) -> pygame.Surface:
        ancho, alto = self.rect.size
        pad = 8
        surf = pygame.Surface((ancho + pad * 2, alto + pad * 2), pygame.SRCALPHA)
        cuerpo = pygame.Rect(pad, pad, ancho, alto)

        pygame.draw.rect(surf, (0, 0, 0, 126), cuerpo.move(0, 5), border_radius=16)
        pygame.draw.rect(surf, (10, 18, 24, 240), cuerpo, border_radius=16)

        miniatura = pygame.Rect(cuerpo.x + 7, cuerpo.y + 7, 112, alto - 14)
        if self.thumbnail is not None:
            thumb = pygame.Surface(miniatura.size, pygame.SRCALPHA)
            thumb.blit(self.thumbnail, (0, 0))
            mascara = pygame.Surface(miniatura.size, pygame.SRCALPHA)
            pygame.draw.rect(
                mascara, (255, 255, 255, 255), mascara.get_rect(), border_radius=10
            )
            thumb.blit(mascara, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
            surf.blit(thumb, miniatura.topleft)
        else:
            pygame.draw.rect(surf, self.dark, miniatura, border_radius=10)
            pygame.draw.rect(surf, self.accent, miniatura, 1, border_radius=10)
            huella = paw_icon(30, self.accent)
            surf.blit(huella, huella.get_rect(center=miniatura.center))

        pygame.draw.rect(
            surf,
            self.accent,
            miniatura,
            2,
            border_radius=10,
        )

        numero = render_text(
            fonts["badge"], f"{int(self.meta.get('id', 1)):02d}", CREAM
        )
        placa = pygame.Surface((36, 26), pygame.SRCALPHA)
        pygame.draw.rect(placa, (8, 14, 18, 220), placa.get_rect(), border_radius=8)
        pygame.draw.rect(placa, self.accent, placa.get_rect(), 1, border_radius=8)
        surf.blit(placa, (miniatura.x + 5, miniatura.y + 5))
        surf.blit(numero, numero.get_rect(center=(miniatura.x + 23, miniatura.y + 18)))

        texto_x = miniatura.right + 14
        nombre = render_text(fonts["name"], str(self.meta.get("name", "")), CREAM)
        surf.blit(nombre, (texto_x, cuerpo.y + 16))

        subtitulo = render_text(
            fonts["body"], str(self.meta.get("subtitle", "")), (206, 228, 234)
        )
        surf.blit(subtitulo, (texto_x, cuerpo.y + 45))

        detalles = render_text(
            fonts["small"],
            f"ENEMIGOS {int(self.meta.get('enemies', 0)):02d}   ·   "
            f"TESOROS {int(self.meta.get('collectibles', 0)):02d}",
            (186, 194, 200),
        )
        surf.blit(detalles, (texto_x, cuerpo.y + 74))

        bioma = render_text(
            fonts["small"], str(self.meta.get("biome", "")).upper(), GOLD_LIGHT
        )
        chip = pygame.Surface((bioma.get_width() + 16, 22), pygame.SRCALPHA)
        pygame.draw.rect(chip, (34, 46, 40, 210), chip.get_rect(), border_radius=7)
        pygame.draw.rect(chip, (120, 110, 58), chip.get_rect(), 1, border_radius=7)
        chip.blit(bioma, bioma.get_rect(center=chip.get_rect().center))
        surf.blit(chip, (texto_x, cuerpo.y + 100))

        return surf

    def hit(self, pos: tuple[int, int]) -> bool:
        return self.rect.collidepoint(pos)

    def set_hover(self, pos: tuple[int, int]) -> bool:
        self.hovered = self.hit(pos)
        return self.hovered

    def reset_hover(self) -> None:
        self.hovered = False
        self._hover_t = 0.0

    def update(self, dt: float) -> None:
        objetivo = 1.0 if (self.hovered or self.selected) else 0.0
        velocidad = min(1.0, max(0.0, dt) * 12.0)
        self._hover_t += (objetivo - self._hover_t) * velocidad

    def draw(self, surface: pygame.Surface, time: float = 0.0) -> None:
        desplazamiento = -round(3.0 * self._hover_t)
        surface.blit(self._base, (self.rect.x - 8, self.rect.y - 8 + desplazamiento))

        if self.selected:
            pygame.draw.rect(
                surface, self.accent, self.rect.move(0, desplazamiento), 3, border_radius=16
            )
            pygame.draw.rect(
                surface,
                (255, 244, 200),
                self.rect.inflate(-8, -8).move(0, desplazamiento),
                1,
                border_radius=13,
            )
            pulso = int(round(math.sin(time * 4.5) * 2))
            pygame.draw.polygon(
                surface,
                GOLD_LIGHT,
                [
                    (self.rect.right - 20, self.rect.centery - 7 + desplazamiento + pulso),
                    (self.rect.right - 12, self.rect.centery + desplazamiento + pulso),
                    (self.rect.right - 20, self.rect.centery + 7 + desplazamiento + pulso),
                ],
            )
        elif self.hovered:
            pygame.draw.rect(
                surface, (255, 238, 176), self.rect.move(0, desplazamiento), 2, border_radius=16
            )
        else:
            pygame.draw.rect(
                surface, (72, 86, 94), self.rect, 1, border_radius=16
            )


__all__ = [
    "Button",
    "LevelCard",
    "Panel",
    "bolt_icon",
    "clock_icon",
    "coin_icon",
    "heart_icon",
    "keycap_surface",
    "paw_icon",
    "skull_icon",
]
