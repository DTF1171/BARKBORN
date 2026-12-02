"""Pantalla de ayuda: controles reales organizados en paneles ilustrados."""

from __future__ import annotations

import pygame

from scenes.scene import Scene, SceneCommand, SceneName
from ui import theme
from ui.assets import load_screen_background
from ui.components import Button, Panel, paw_icon
from ui.text import render_text

# Cada bloque usa únicamente controles y mecánicas implementados en el juego.
SECCIONES = (
    (
        "MOVIMIENTO",
        pygame.Rect(24, 98, 240, 128),
        (
            "A / D  ·  IZQ / DER",
            "Mover a Dahiana",
            "P  ·  Pausar la partida",
            "R  ·  Reintentar el nivel",
        ),
    ),
    (
        "SALTO",
        pygame.Rect(280, 98, 240, 128),
        (
            "ESPACIO / W / ARRIBA",
            "Saltar",
            "Buffer de entrada y tiempo coyote",
            "Puedes saltar mientras avanzas",
        ),
    ),
    (
        "DISPARO",
        pygame.Rect(536, 98, 240, 128),
        (
            "J",
            "Bláster ancestral",
            "Mantén J para disparar en ráfaga",
            "Dispara hacia donde mira Dahiana",
        ),
    ),
    (
        "HABILIDADES APOLO Y LUNA",
        pygame.Rect(24, 238, 496, 128),
        (
            "E  ·  Activar habilidad   (enfriamiento de 12 s)",
            "APOLO · RASTREO: distrae a los enemigos durante 4 s.",
            "LUNA · BLOQUEO: escudo de 6 s que absorbe un golpe.",
            "El compañero te sigue y salta automáticamente.",
        ),
    ),
    (
        "NAVEGACIÓN DE MENÚS",
        pygame.Rect(536, 238, 240, 128),
        (
            "W/S o FLECHAS  ·  Navegar",
            "ENTER / ESPACIO  ·  Confirmar",
            "ESC  ·  Volver al menú",
            "RATÓN  ·  Señalar y hacer clic",
        ),
    ),
)


class HelpScene(Scene):
    """Muestra los controles del juego en paneles por categoría."""

    def __init__(self) -> None:
        self._background = load_screen_background("help", theme.WINDOW_SIZE)
        self._font_subtitle = pygame.font.Font(None, 17)
        self._font_section = pygame.font.Font(None, 18)
        self._font_body = pygame.font.Font(None, 15)
        self._font_footer = pygame.font.Font(None, 14)
        self._font_button = pygame.font.Font(None, 20)

        self._subtitle = render_text(
            self._font_subtitle,
            "AYUDA · CONTROLES Y HABILIDADES",
            (255, 236, 180),
        )
        self._footer = render_text(
            self._font_footer,
            "Todos los controles listados están implementados en el juego.",
            (224, 230, 232),
        )
        self._paw = paw_icon(16, (255, 222, 128))
        self._blocks = self._build_blocks()
        self._back = Button(
            "VOLVER", (660, 398, 116, 30), self._font_button, style="stone"
        )
        self._time = 0.0

    def _build_blocks(self) -> list[tuple[Panel, pygame.Surface, list[pygame.Surface], pygame.Rect]]:
        bloques = []
        for titulo, rect, lineas in SECCIONES:
            panel = Panel(rect, fill=(9, 17, 23, 214), radius=14)
            encabezado = render_text(self._font_section, titulo, (132, 220, 255))
            textos = [
                render_text(self._font_body, linea, (238, 236, 226))
                for linea in lineas
            ]
            bloques.append((panel, encabezado, textos, rect))
        return bloques

    # ------------------------------------------------------------------
    # Entrada
    # ------------------------------------------------------------------
    def handle_event(self, event: pygame.event.Event) -> SceneCommand | None:
        if event.type == pygame.MOUSEMOTION:
            self._back.set_hover(event.pos)
            return None
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self._back.hit(event.pos):
                return SceneCommand.change(SceneName.MAIN_MENU)
            return None
        if event.type == pygame.KEYDOWN and event.key in (
            pygame.K_ESCAPE,
            pygame.K_RETURN,
            pygame.K_KP_ENTER,
            pygame.K_SPACE,
        ):
            return SceneCommand.change(SceneName.MAIN_MENU)
        return None

    def update(self, dt: float) -> None:
        self._time += max(0.0, dt)
        self._back.update(dt)

    # ------------------------------------------------------------------
    # Dibujo
    # ------------------------------------------------------------------
    def draw(self, surface: pygame.Surface) -> None:
        surface.blit(self._background.surface, (0, 0))

        surface.blit(
            self._subtitle,
            self._subtitle.get_rect(center=(theme.WINDOW_WIDTH // 2, 80)),
        )

        for panel, encabezado, textos, rect in self._blocks:
            panel.draw(surface)
            surface.blit(self._paw, (rect.x + 14, rect.y + 11))
            surface.blit(encabezado, (rect.x + 34, rect.y + 10))
            pygame.draw.line(
                surface,
                (255, 206, 74),
                (rect.x + 14, rect.y + 31),
                (rect.right - 14, rect.y + 31),
                1,
            )
            for indice, texto in enumerate(textos):
                surface.blit(texto, (rect.x + 16, rect.y + 38 + indice * 20))

        surface.blit(self._footer, (26, 408))
        self._back.draw(surface, self._time)

        if not self._background.available:
            aviso = render_text(
                self._font_footer, self._background.aviso, (255, 224, 150)
            )
            surface.blit(aviso, (26, theme.WINDOW_HEIGHT - 18))
