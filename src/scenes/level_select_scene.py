"""Selector de nivel: cuatro tarjetas ilustradas de los biomas de Colombia."""

from __future__ import annotations

import pygame

from scenes.scene import SESSION, Scene, SceneCommand, SceneName
from ui import theme
from ui.assets import load_screen_background, load_stage_thumbnail
from ui.components import LevelCard
from ui.text import render_text
from world.level_loader import LEVEL_BACKGROUNDS, level_metadata

BIOME_COLORS: dict[str, tuple[tuple[int, int, int], tuple[int, int, int]]] = {
    "pacifico": ((22, 126, 190), (124, 224, 255)),
    "amazonas": ((30, 128, 74), (154, 232, 132)),
    "paramo": ((46, 108, 132), (176, 232, 244)),
    "tatacoa": ((178, 96, 44), (255, 206, 122)),
}

CARD_W = 346
CARD_H = 132
CARD_GAP_X = 22
CARD_GAP_Y = 16
GRID_X = (theme.WINDOW_WIDTH - (CARD_W * 2 + CARD_GAP_X)) // 2
GRID_Y = 84


class LevelSelectScene(Scene):
    """Mapa de campaña con cuatro destinos y navegación por teclado o ratón."""

    def __init__(self) -> None:
        self._background = load_screen_background("level_select", theme.WINDOW_SIZE)
        self._levels = level_metadata()
        self._index = 0
        self._time = 0.0

        self._font_title = pygame.font.Font(None, 40)
        self._font_subtitle = pygame.font.Font(None, 18)
        self._font_small = pygame.font.Font(None, 14)
        self._fonts = {
            "name": pygame.font.Font(None, 24),
            "body": pygame.font.Font(None, 16),
            "small": pygame.font.Font(None, 13),
            "badge": pygame.font.Font(None, 24),
        }

        self._cards: list[LevelCard] = []
        self._build_cards()

        self._title = render_text(
            self._font_title, "SELECCIONA TU DESTINO", (255, 236, 180)
        )
        self._subtitle = render_text(
            self._font_subtitle,
            "Cuatro biomas, una leyenda. Elige dónde comienza la aventura.",
            (224, 240, 246),
        )
        self._footer = render_text(
            self._font_small,
            "A/D · W/S: ELEGIR     ENTER / ESPACIO: JUGAR     ESC: VOLVER     RATÓN: CLIC",
            (232, 238, 240),
        )
        self._footer_rect = self._footer.get_rect(
            center=(theme.WINDOW_WIDTH // 2, theme.WINDOW_HEIGHT - 20)
        )
        self._footer_bar = pygame.Surface(
            (self._footer.get_width() + 30, 24), pygame.SRCALPHA
        )
        self._footer_bar.fill((6, 12, 16, 190))

    # ------------------------------------------------------------------
    # Construcción
    # ------------------------------------------------------------------
    def _build_cards(self) -> None:
        self._cards = []
        for index, meta in enumerate(self._levels):
            rect = self._card_rect(index)
            dark, light = BIOME_COLORS.get(
                meta["biome"], ((40, 70, 90), (180, 220, 240))
            )
            ruta = meta.get("background") or LEVEL_BACKGROUNDS[index]
            thumbnail = load_stage_thumbnail(ruta, (112, CARD_H - 14))
            self._cards.append(
                LevelCard(
                    meta,
                    rect,
                    self._fonts,
                    thumbnail,
                    accent=light,
                    dark=dark,
                )
            )

    @staticmethod
    def _card_rect(index: int) -> pygame.Rect:
        column = index % 2
        row = index // 2
        return pygame.Rect(
            GRID_X + column * (CARD_W + CARD_GAP_X),
            GRID_Y + row * (CARD_H + CARD_GAP_Y),
            CARD_W,
            CARD_H,
        )

    def on_enter(self) -> None:
        self._index = max(0, min(len(self._levels) - 1, SESSION.start_level))
        self._levels = level_metadata()
        self._build_cards()
        self._sync_selection()

    # ------------------------------------------------------------------
    # Entrada
    # ------------------------------------------------------------------
    def handle_event(self, event: pygame.event.Event) -> SceneCommand | None:
        if event.type == pygame.MOUSEMOTION:
            self._update_hover(event.pos)
            return None
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for indice, card in enumerate(self._cards):
                if card.hit(event.pos):
                    self._index = indice
                    self._sync_selection()
                    return self._play()
            return None
        if event.type != pygame.KEYDOWN:
            return None

        if event.key == pygame.K_ESCAPE:
            return SceneCommand.change(SceneName.MAIN_MENU)
        if event.key in (pygame.K_LEFT, pygame.K_a):
            self._index = (self._index - 1) % len(self._levels)
        elif event.key in (pygame.K_RIGHT, pygame.K_d):
            self._index = (self._index + 1) % len(self._levels)
        elif event.key in (pygame.K_UP, pygame.K_w):
            self._index = (self._index - 2) % len(self._levels)
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self._index = (self._index + 2) % len(self._levels)
        elif event.key in (
            pygame.K_RETURN,
            pygame.K_KP_ENTER,
            pygame.K_SPACE,
        ):
            return self._play()
        elif pygame.K_1 <= event.key <= pygame.K_4:
            self._index = event.key - pygame.K_1
            return self._play()
        else:
            return None

        self._sync_selection()
        return None

    def _update_hover(self, pos: tuple[int, int]) -> None:
        for indice, card in enumerate(self._cards):
            if card.set_hover(pos):
                self._index = indice
                self._sync_selection()

    def _sync_selection(self) -> None:
        for indice, card in enumerate(self._cards):
            card.selected = indice == self._index

    def _play(self) -> SceneCommand:
        SESSION.start_level = self._index
        return SceneCommand.change(SceneName.GAME)

    # ------------------------------------------------------------------
    # Actualización y dibujo
    # ------------------------------------------------------------------
    def update(self, dt: float) -> None:
        self._time += max(0.0, dt)
        for card in self._cards:
            card.update(dt)

    def draw(self, surface: pygame.Surface) -> None:
        surface.blit(self._background.surface, (0, 0))

        surface.blit(
            self._title, self._title.get_rect(center=(theme.WINDOW_WIDTH // 2, 30))
        )
        surface.blit(
            self._subtitle,
            self._subtitle.get_rect(center=(theme.WINDOW_WIDTH // 2, 58)),
        )
        pygame.draw.line(
            surface,
            (255, 214, 122),
            (theme.WINDOW_WIDTH // 2 - 190, 72),
            (theme.WINDOW_WIDTH // 2 + 190, 72),
            1,
        )

        for card in self._cards:
            card.draw(surface, self._time)

        surface.blit(
            self._footer_bar,
            self._footer_bar.get_rect(center=self._footer_rect.center),
        )
        surface.blit(self._footer, self._footer_rect)

        if not self._background.available:
            aviso = render_text(
                self._font_small, self._background.aviso, (255, 224, 150)
            )
            surface.blit(aviso, (16, theme.WINDOW_HEIGHT - 22))
