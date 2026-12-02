"""Tabla de puntajes persistentes de BARKBORN."""

from __future__ import annotations

import pygame

from scenes.scene import SESSION, Scene, SceneCommand, SceneName
from systems.score_storage import ScoreRecord, load_scores
from ui import theme
from ui.assets import load_screen_background
from ui.components import Button, Panel, paw_icon
from ui.text import render_text

COLUMNS = (
    ("#", 44),
    ("PUNTOS", 92),
    ("TIEMPO", 186),
    ("NIVEL", 258),
    ("COMPAÑERO", 334),
    ("RESULTADO", 466),
    ("FECHA", 642),
)
ROW_HEIGHT = 22
TABLE_TOP = 178
TABLE_PANEL = pygame.Rect(24, 142, 752, 262)
MEDAL_COLORS = ((255, 214, 92), (206, 214, 222), (214, 150, 92))


def _format_time(seconds: float) -> str:
    total = max(0, int(round(seconds)))
    return f"{total // 60:02d}:{total % 60:02d}"


class ScoresScene(Scene):
    """Muestra el ranking guardado en ``data/scores.json``."""

    def __init__(self) -> None:
        self._background = load_screen_background("scores", theme.WINDOW_SIZE)
        self.records: list[ScoreRecord] = []
        self._rows: list[list[pygame.Surface]] = []
        self._time = 0.0

        self._font_subtitle = pygame.font.Font(None, 15)
        self._font_header = pygame.font.Font(None, 14)
        self._font_row = pygame.font.Font(None, 17)
        self._font_empty = pygame.font.Font(None, 22)
        self._font_body = pygame.font.Font(None, 15)
        self._font_button = pygame.font.Font(None, 19)

        self._panel = Panel(TABLE_PANEL, fill=(8, 14, 20, 222), radius=14)
        self._subtitle = render_text(
            self._font_subtitle,
            "MEJORES EXPEDICIONES  ·  TOP 10",
            (255, 236, 180),
        )
        self._header = [
            render_text(self._font_header, label, (154, 216, 244))
            for label, _ in COLUMNS
        ]

        self._empty_title = render_text(
            self._font_empty, "AÚN NO HAY LEYENDAS", (255, 226, 150)
        )
        self._empty_body = render_text(
            self._font_body,
            "Completa una expedición para registrar tu puntaje.",
            (232, 238, 240),
        )
        self._empty_hint = render_text(
            self._font_subtitle,
            "Los récords se guardan automáticamente en data/scores.json.",
            (188, 202, 208),
        )
        self._paw = paw_icon(42, (255, 214, 122))

        self._back = Button(
            "VOLVER", (660, 408, 116, 30), self._font_button, style="stone"
        )
        self._footer_text = render_text(
            self._font_subtitle,
            "ESC · ENTER · ESPACIO: VOLVER AL MENÚ",
            (214, 220, 224),
        )

    # ------------------------------------------------------------------
    # Ciclo de escena
    # ------------------------------------------------------------------
    def on_enter(self) -> None:
        self.records = load_scores()
        if SESSION.last_outcome:
            texto = (
                f"ÚLTIMA PARTIDA: {SESSION.last_score} PTS · "
                f"{_format_time(SESSION.last_time)} · {SESSION.last_outcome}"
            )
            self._footer_text = render_text(
                self._font_subtitle, texto, (255, 214, 122)
            )
        else:
            self._footer_text = render_text(
                self._font_subtitle,
                "ESC · ENTER · ESPACIO: VOLVER AL MENÚ",
                (214, 220, 224),
            )
        self._rows = [
            [
                render_text(
                    self._font_row,
                    value,
                    (255, 226, 140) if index == 0 else (232, 236, 238),
                )
                for value in self._row_values(record, index + 1)
            ]
            for index, record in enumerate(self.records)
        ]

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

    @staticmethod
    def _row_values(record: ScoreRecord, position: int) -> tuple[str, ...]:
        return (
            f"{position:02d}",
            f"{record.score:,}".replace(",", "."),
            _format_time(record.time_seconds),
            f"{record.level_reached}/4",
            record.companion,
            record.outcome,
            record.date[5:16] if len(record.date) >= 16 else record.date,
        )

    # ------------------------------------------------------------------
    # Dibujo
    # ------------------------------------------------------------------
    def draw(self, surface: pygame.Surface) -> None:
        surface.blit(self._background.surface, (0, 0))
        surface.blit(
            self._subtitle,
            self._subtitle.get_rect(center=(theme.WINDOW_WIDTH // 2, 126)),
        )

        self._panel.draw(surface)

        for (_, x), imagen in zip(COLUMNS, self._header):
            surface.blit(imagen, (x, TABLE_TOP - 22))
        pygame.draw.line(
            surface,
            (92, 116, 128),
            (TABLE_PANEL.x + 12, TABLE_TOP - 4),
            (TABLE_PANEL.right - 12, TABLE_TOP - 4),
            1,
        )

        if not self.records:
            self._draw_empty(surface)
        else:
            for index, fila in enumerate(self._rows):
                y = TABLE_TOP + index * ROW_HEIGHT
                fila_rect = pygame.Rect(
                    TABLE_PANEL.x + 8,
                    y - 3,
                    TABLE_PANEL.width - 16,
                    ROW_HEIGHT - 2,
                )
                if index < 3:
                    pygame.draw.rect(
                        surface,
                        (44, 48, 38) if index == 0 else (24, 30, 36),
                        fila_rect,
                        border_radius=6,
                    )
                    pygame.draw.rect(
                        surface,
                        MEDAL_COLORS[index],
                        (fila_rect.x, fila_rect.y, 3, fila_rect.height),
                        border_radius=2,
                    )
                elif index % 2 == 0:
                    pygame.draw.rect(
                        surface, (18, 28, 36), fila_rect, border_radius=6
                    )

                for imagen, (_, x) in zip(fila, COLUMNS):
                    surface.blit(imagen, (x, y - 4))

        surface.blit(self._footer_text, (26, 414))
        self._back.draw(surface, self._time)

        if not self._background.available:
            aviso = render_text(
                self._font_subtitle, self._background.aviso, (255, 224, 150)
            )
            surface.blit(aviso, (26, theme.WINDOW_HEIGHT - 16))

    def _draw_empty(self, surface: pygame.Surface) -> None:
        centro = (theme.WINDOW_WIDTH // 2, 262)
        surface.blit(self._paw, self._paw.get_rect(center=(centro[0], centro[1] - 34)))
        surface.blit(
            self._empty_title,
            self._empty_title.get_rect(center=(centro[0], centro[1] + 8)),
        )
        surface.blit(
            self._empty_body,
            self._empty_body.get_rect(center=(centro[0], centro[1] + 38)),
        )
        surface.blit(
            self._empty_hint,
            self._empty_hint.get_rect(center=(centro[0], centro[1] + 62)),
        )
