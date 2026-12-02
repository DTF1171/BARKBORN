"""Créditos del proyecto BARKBORN."""

from __future__ import annotations

import pygame

from scenes.scene import Scene, SceneCommand, SceneName
from ui import theme
from ui.assets import load_screen_background
from ui.components import Button, Panel, paw_icon
from ui.text import render_text

BLOQUES = (
    ("BARKBORN", (255, 214, 122), 34),
    ("Run and gun 2D · Computación Gráfica IS623", (206, 244, 255), 20),
    ("", (0, 0, 0), 10),
    ("EQUIPO DE DESARROLLO", (255, 206, 74), 18),
    ("Daniel Alberto Trujillo Franco y equipo BARKBORN", (238, 236, 226), 19),
    ("", (0, 0, 0), 8),
    ("TECNOLOGÍAS", (255, 206, 74), 18),
    ("Python 3.13 · Pygame 2.6.1 · JSON · Git", (238, 236, 226), 19),
    ("Rasterización, curvas de Bézier y transformaciones 2D propias", (206, 216, 224), 16),
    ("", (0, 0, 0), 8),
    ("AGRADECIMIENTOS", (255, 206, 74), 18),
    ("Universidad Tecnológica de Pereira · CRIE", (238, 236, 226), 19),
    ("", (0, 0, 0), 6),
    ("Dahiana, Apolo y Luna te esperan en la próxima aventura.", (255, 236, 172), 17),
)


class CreditsScene(Scene):
    """Presenta los créditos actuales sobre la ilustración del atardecer."""

    def __init__(self) -> None:
        self._background = load_screen_background("credits", theme.WINDOW_SIZE)
        self._font_footer = pygame.font.Font(None, 14)
        self._font_button = pygame.font.Font(None, 19)
        self._time = 0.0

        self._panel = Panel(
            pygame.Rect(128, 30, 544, 386), fill=(12, 17, 25, 202), radius=20
        )
        self._lines: list[pygame.Surface] = []
        heights: list[int] = []
        for texto, color, size in BLOQUES:
            if not texto:
                self._lines.append(pygame.Surface((1, size), pygame.SRCALPHA))
                heights.append(size)
                continue
            font = pygame.font.Font(None, size)
            imagen = render_text(font, texto, color)
            self._lines.append(imagen)
            heights.append(max(size + 6, imagen.get_height()))
        self._heights = heights

        self._paw = paw_icon(16, (255, 222, 128))
        self._back = Button(
            "VOLVER", (660, 410, 116, 28), self._font_button, style="stone"
        )
        self._footer = render_text(
            self._font_footer,
            "ESC · ENTER · ESPACIO: VOLVER AL MENÚ",
            (244, 230, 212),
        )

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

    def draw(self, surface: pygame.Surface) -> None:
        surface.blit(self._background.surface, (0, 0))
        self._panel.draw(surface)

        y = 43
        for (texto, _, _), imagen, alto in zip(BLOQUES, self._lines, self._heights):
            if imagen.get_width() > 1:
                surface.blit(imagen, imagen.get_rect(center=(400, y + alto // 2)))
                if texto in ("EQUIPO DE DESARROLLO", "TECNOLOGÍAS", "AGRADECIMIENTOS"):
                    linea_y = y + alto + 1
                    pygame.draw.line(
                        surface,
                        (154, 132, 82),
                        (206, linea_y),
                        (594, linea_y),
                        1,
                    )
            y += alto

        surface.blit(self._paw, self._paw.get_rect(center=(400, 393)))
        surface.blit(self._footer, (26, 422))
        self._back.draw(surface, self._time)

        if not self._background.available:
            aviso = render_text(
                self._font_footer, self._background.aviso, (255, 224, 150)
            )
            surface.blit(aviso, (26, 18))
