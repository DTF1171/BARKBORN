"""Cámara 2D con seguimiento suave y límites del escenario."""

from __future__ import annotations

import pygame

FOLLOW_FACTOR = 7.0
SNAP_EPSILON = 0.5


class Camera:
    """Ventana de visualización sobre un escenario de mayor tamaño."""

    def __init__(
        self,
        viewport: tuple[int, int],
        level_size: tuple[int, int],
    ) -> None:
        self.viewport = pygame.Rect(0, 0, *viewport)
        self.level_width, self.level_height = level_size
        self.offset = pygame.Vector2(0.0, 0.0)

    @property
    def x(self) -> int:
        return int(self.offset.x)

    @property
    def y(self) -> int:
        return int(self.offset.y)

    def _target_x(self, target: pygame.Rect) -> float:
        raw = target.centerx - self.viewport.width / 2
        max_x = max(0, self.level_width - self.viewport.width)
        return min(max_x, max(0.0, raw))

    def snap_to(self, target: pygame.Rect) -> None:
        """Coloca la cámara de golpe sobre el objetivo."""
        self.offset.update(self._target_x(target), 0.0)

    def update(self, dt: float, target: pygame.Rect) -> None:
        """Sigue al objetivo con suavizado independiente del framerate."""
        target_x = self._target_x(target)
        factor = min(1.0, max(0.0, dt) * FOLLOW_FACTOR)
        self.offset.x += (target_x - self.offset.x) * factor
        if abs(target_x - self.offset.x) < SNAP_EPSILON:
            self.offset.x = target_x
        self.offset.y = 0.0

    def apply(self, rect: pygame.Rect) -> pygame.Rect:
        """Convierte un rectángulo del mundo a coordenadas de pantalla."""
        return pygame.Rect(
            rect.x - self.x,
            rect.y - self.y,
            rect.width,
            rect.height,
        )

    def visible(self, rect: pygame.Rect, margin: int = 96) -> bool:
        """Indica si el rectángulo puede aparecer en pantalla.

        La comparación se hace en coordenadas de pantalla: restar ``self.x``
        es imprescindible para que las plataformas y entidades de la derecha
        del nivel no desaparezcan cuando la cámara avanza.
        """
        left = rect.left - self.x
        right = rect.right - self.x
        return right >= -margin and left <= self.viewport.width + margin
