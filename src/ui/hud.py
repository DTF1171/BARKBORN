"""HUD del prototipo: salud, compañero, habilidad y avisos."""

from __future__ import annotations

import math

import pygame

from entities.companion import (
    ABILITY_COOLDOWN,
    COMPANION_ORDER,
    PROFILES,
    draw_companion_icon,
)
from ui import theme
from ui.text import render_text

CONTROLS_TEXT = (
    "A/D MOVER   ESPACIO SALTAR   J DISPARAR   "
    "E HABILIDAD   ESC MENÚ"
)
PANEL_SIZE = (252, 70)
PANEL_MARGIN = 12


class HUD:
    """Dibuja la información de partida en coordenadas de pantalla."""

    def __init__(self) -> None:
        self._font_small = pygame.font.Font(None, 16)
        self._font_body = pygame.font.Font(None, 20)
        self._font_name = pygame.font.Font(None, 26)
        self._font_title = pygame.font.Font(None, 46)
        self._font_description = pygame.font.Font(None, 15)

        self._controls = render_text(
            self._font_small, CONTROLS_TEXT, theme.TEXT_MUTED
        )
        self._select_title = render_text(
            self._font_title, "ELIGE TU COMPAÑERO", theme.ACCENT_COLOR
        )
        self._select_subtitle = render_text(
            self._font_small,
            "A/D o FLECHAS para elegir   ·   ENTER/ESPACIO para confirmar",
            theme.TEXT_MUTED,
        )
        self._select_footer = render_text(
            self._font_small, "ESC: VOLVER AL MENÚ", theme.TEXT_MUTED
        )
        self._message_hint = render_text(
            self._font_body, "R: REINTENTAR      ESC: MENÚ", theme.TEXT_COLOR
        )

        self._panel = pygame.Surface(PANEL_SIZE, pygame.SRCALPHA)
        self._panel.fill((6, 10, 14, 198))
        self._veil = pygame.Surface(theme.WINDOW_SIZE, pygame.SRCALPHA)
        self._veil.fill((4, 6, 10, 205))
        self._message_veil = pygame.Surface(
            theme.WINDOW_SIZE, pygame.SRCALPHA
        )
        self._message_veil.fill((4, 6, 10, 172))
        self._card_panel = pygame.Surface((280, 198), pygame.SRCALPHA)
        self._card_panel.fill((8, 14, 20, 214))

        self._card_text: dict[str, dict[str, pygame.Surface]] = {}
        for indice, kind in enumerate(COMPANION_ORDER):
            perfil = PROFILES[kind]
            self._card_text[kind] = {
                "name": render_text(
                    self._font_name, perfil.name, theme.TEXT_COLOR
                ),
                "ability": render_text(
                    self._font_small, perfil.ability, theme.ACCENT_COLOR
                ),
                "description": render_text(
                    self._font_description,
                    perfil.description,
                    theme.TEXT_MUTED,
                ),
                "key": render_text(
                    self._font_small, str(indice + 1), theme.TEXT_MUTED
                ),
            }

        self._cooldown_cache: dict[str, pygame.Surface] = {}
        self._enemies_cache: dict[int, pygame.Surface] = {}

    def reset(self) -> None:
        self._cooldown_cache.clear()
        self._enemies_cache.clear()

    def draw(self, surface: pygame.Surface, world: object) -> None:
        self._draw_hearts(surface, world.player)  # type: ignore[attr-defined]
        self._draw_enemies(surface, world.enemies_remaining)  # type: ignore[attr-defined]

        companion = world.companion  # type: ignore[attr-defined]
        if companion is not None:
            self._draw_companion(surface, companion)

        surface.blit(
            self._controls,
            (286, theme.WINDOW_HEIGHT - 20),
        )

    def _draw_hearts(self, surface: pygame.Surface, player: object) -> None:
        for indice in range(5):
            self._heart(
                surface,
                16 + indice * 19,
                14,
                indice < player.health,  # type: ignore[attr-defined]
            )

    @staticmethod
    def _heart(
        surface: pygame.Surface, x: int, y: int, filled: bool
    ) -> None:
        color = (228, 72, 82) if filled else (58, 62, 70)
        pygame.draw.circle(surface, color, (x + 3, y + 4), 4)
        pygame.draw.circle(surface, color, (x + 9, y + 4), 4)
        pygame.draw.polygon(
            surface,
            color,
            [(x - 1, y + 5), (x + 13, y + 5), (x + 6, y + 15)],
        )

    def _draw_enemies(self, surface: pygame.Surface, remaining: int) -> None:
        texto = self._enemies_cache.get(remaining)
        if texto is None:
            texto = render_text(
                self._font_small,
                f"ENEMIGOS {remaining}",
                theme.TEXT_COLOR,
            )
            self._enemies_cache[remaining] = texto
        surface.blit(
            texto,
            (theme.WINDOW_WIDTH - 16 - texto.get_width(), 14),
        )

    def _draw_companion(
        self, surface: pygame.Surface, companion: object
    ) -> None:
        x = PANEL_MARGIN
        y = theme.WINDOW_HEIGHT - PANEL_SIZE[1] - PANEL_MARGIN
        surface.blit(self._panel, (x, y))

        perfil = companion.profile  # type: ignore[attr-defined]
        draw_companion_icon(
            surface,
            companion.kind,  # type: ignore[attr-defined]
            (x + 26, y + 34),
            scale=0.62,
            facing=1,
        )

        nombre = render_text(self._font_body, perfil.name, theme.TEXT_COLOR)
        surface.blit(nombre, (x + 52, y + 7))
        habilidad = render_text(
            self._font_small, perfil.ability, theme.TEXT_MUTED
        )
        surface.blit(habilidad, (x + 52, y + 27))

        restante = companion.cooldown_remaining  # type: ignore[attr-defined]
        listo = restante <= 0.0
        estado = "LISTA" if listo else f"{math.ceil(restante)} s"
        texto = self._cooldown_cache.get(estado)
        if texto is None:
            color = (126, 220, 140) if listo else theme.TEXT_MUTED
            texto = render_text(self._font_small, estado, color)
            self._cooldown_cache[estado] = texto
        surface.blit(
            texto,
            (x + PANEL_SIZE[0] - 12 - texto.get_width(), y + 7),
        )

        barra_x = x + 52
        barra_y = y + 48
        barra_ancho = PANEL_SIZE[0] - 64
        pygame.draw.rect(
            surface,
            (34, 38, 46),
            (barra_x, barra_y, barra_ancho, 7),
            border_radius=3,
        )
        if listo:
            proporcion = 1.0
            color_barra = theme.ACCENT_COLOR
        else:
            proporcion = 1.0 - restante / ABILITY_COOLDOWN
            color_barra = (116, 178, 224)
        pygame.draw.rect(
            surface,
            color_barra,
            (barra_x, barra_y, int(barra_ancho * proporcion), 7),
            border_radius=3,
        )

    def draw_companion_select(
        self, surface: pygame.Surface, index: int
    ) -> None:
        surface.blit(self._veil, (0, 0))
        surface.blit(
            self._select_title,
            self._select_title.get_rect(center=(400, 74)),
        )
        surface.blit(
            self._select_subtitle,
            self._select_subtitle.get_rect(center=(400, 112)),
        )

        for indice, kind in enumerate(COMPANION_ORDER):
            rect = pygame.Rect(100 + indice * 300, 158, 280, 198)
            surface.blit(self._card_panel, rect.topleft)
            seleccionado = indice == index
            borde = theme.ACCENT_COLOR if seleccionado else (62, 70, 78)
            pygame.draw.rect(
                surface, borde, rect, 3 if seleccionado else 1,
                border_radius=12,
            )

            draw_companion_icon(
                surface,
                kind,
                (rect.centerx, rect.top + 58),
                scale=1.35,
                facing=1,
            )

            textos = self._card_text[kind]
            surface.blit(
                textos["name"],
                textos["name"].get_rect(center=(rect.centerx, rect.top + 112)),
            )
            surface.blit(
                textos["ability"],
                textos["ability"].get_rect(
                    center=(rect.centerx, rect.top + 138)
                ),
            )
            surface.blit(
                textos["description"],
                textos["description"].get_rect(
                    center=(rect.centerx, rect.top + 164)
                ),
            )
            surface.blit(
                textos["key"],
                (rect.right - 20, rect.top + 12),
            )

        surface.blit(
            self._select_footer,
            self._select_footer.get_rect(center=(400, 398)),
        )

    def draw_message(
        self,
        surface: pygame.Surface,
        title: str,
        color: tuple[int, int, int],
    ) -> None:
        surface.blit(self._message_veil, (0, 0))
        texto = render_text(self._font_title, title, color)
        surface.blit(texto, texto.get_rect(center=(400, 186)))
        surface.blit(
            self._message_hint,
            self._message_hint.get_rect(center=(400, 242)),
        )
