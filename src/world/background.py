"""Fondos ilustrados por nivel, con escalado uniforme y capas preparadas.

El fondo actual es una sola imagen por nivel. ``LevelBackground`` ya trabaja
con una lista ordenada de capas con factor de paralaje, de modo que en el
futuro se puedan añadir capas independientes (cielo, montañas, vegetación)
sin cambiar el contrato de dibujo del nivel.

Nota de alcance: con una sola imagen desplazada no existe paralaje real; el
factor 1.0 significa que la imagen acompaña a la cámara píxel a píxel.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pygame

PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Por encima de este factor una imagen se vería demasiado ampliada. En ese
# caso se ajusta a la altura y se repite en espejo para no deformarla.
MAX_UPSCALE = 1.35

_CACHE: dict[tuple[str, int, int], pygame.Surface | None] = {}


@dataclass
class BackgroundLayer:
    """Una capa del fondo.

    ``parallax`` 1.0 acompaña a la cámara 1:1; valores menores producen un
    desplazamiento más lento (paralaje) cuando se añadan más capas.
    """

    surface: pygame.Surface
    parallax: float = 1.0
    offset_x: int = 0
    offset_y: int = 0
    repeat: bool = False


class LevelBackground:
    """Fondo compuesto por capas dibujadas de atrás hacia delante."""

    def __init__(self, layers: list[BackgroundLayer]) -> None:
        self.layers = list(layers)

    @classmethod
    def from_image(
        cls,
        surface: pygame.Surface,
        parallax: float = 1.0,
    ) -> "LevelBackground":
        """Crea un fondo de una sola capa a partir de una imagen ya escalada."""
        return cls([BackgroundLayer(surface=surface, parallax=parallax)])

    def draw(self, target: pygame.Surface, camera_x: float) -> None:
        """Dibuja las capas en orden; la primera queda al fondo."""
        for layer in self.layers:
            self._draw_layer(target, layer, camera_x)

    @staticmethod
    def _draw_layer(
        target: pygame.Surface,
        layer: BackgroundLayer,
        camera_x: float,
    ) -> None:
        surface = layer.surface
        width = surface.get_width()
        if width <= 0:
            return

        offset = int(round(camera_x * layer.parallax)) + layer.offset_x
        if not layer.repeat:
            target.blit(surface, (-offset, layer.offset_y))
            return

        # Repetición horizontal para capas más estrechas que el nivel.
        start = offset % width
        x = -start
        target_w = target.get_width()
        while x < target_w:
            target.blit(surface, (x, layer.offset_y))
            x += width


def resolve_background_path(value: str | None) -> Path | None:
    """Resuelve una ruta relativa al proyecto; ``None`` si está vacía."""
    if not value:
        return None
    path = Path(value)
    if not path.is_absolute():
        path = PROJECT_ROOT / path
    return path


def load_stage_background(
    value: str | None,
    level_size: tuple[int, int],
) -> pygame.Surface | None:
    """Carga y prepara el fondo de un nivel.

    Devuelve una superficie del tamaño exacto del nivel o ``None`` si la ruta
    está vacía, el archivo no existe o la imagen no se puede leer. Nunca
    propaga errores de carga: el nivel conserva su fondo procedural.
    """
    path = resolve_background_path(value)
    if path is None:
        return None

    level_width, level_height = level_size
    key = (str(path), level_width, level_height)
    if key in _CACHE:
        return _CACHE[key]

    try:
        if not path.is_file():
            _CACHE[key] = None
            return None
        image = pygame.image.load(str(path))
        if pygame.display.get_surface() is not None:
            image = image.convert()
        prepared = _prepare_image(image, level_size)
    except (pygame.error, OSError, ValueError):
        _CACHE[key] = None
        return None

    _CACHE[key] = prepared
    return prepared


def clear_background_cache() -> None:
    """Vacía la caché (útil en pruebas o al recargar recursos)."""
    _CACHE.clear()


def _prepare_image(
    image: pygame.Surface,
    level_size: tuple[int, int],
) -> pygame.Surface:
    """Escala conservando la proporción y recorta al tamaño del nivel."""
    level_width, level_height = level_size
    image_width, image_height = image.get_size()
    if image_width <= 0 or image_height <= 0:
        raise ValueError("imagen sin dimensiones")

    cover_scale = max(level_width / image_width, level_height / image_height)
    if cover_scale <= MAX_UPSCALE:
        return _scale_cover(image, cover_scale, level_width, level_height)

    # La imagen tendría que ampliarse demasiado para cubrir el nivel: se
    # ajusta a la altura y se repite en espejo, sin deformar la proporción.
    height_scale = max(1.0, level_height / image_height)
    scaled = pygame.transform.smoothscale(
        image,
        (
            max(1, int(round(image_width * height_scale))),
            max(1, int(round(image_height * height_scale))),
        ),
    )
    return _tile_horizontally(scaled, level_width, level_height)


def _scale_cover(
    image: pygame.Surface,
    scale: float,
    level_width: int,
    level_height: int,
) -> pygame.Surface:
    """Escala uniformemente y recorta anclando el borde inferior."""
    scaled_width = max(level_width, int(round(image.get_width() * scale)))
    scaled_height = max(level_height, int(round(image.get_height() * scale)))
    scaled = pygame.transform.smoothscale(
        image, (scaled_width, scaled_height)
    )
    left = max(0, (scaled_width - level_width) // 2)
    top = max(0, scaled_height - level_height)
    return scaled.subsurface(
        (left, top, level_width, level_height)
    ).copy()


def _tile_horizontally(
    image: pygame.Surface,
    level_width: int,
    level_height: int,
) -> pygame.Surface:
    """Repite una imagen en espejo para cubrir un nivel muy ancho."""
    image_width, image_height = image.get_size()
    top = max(0, image_height - level_height)
    base = image.subsurface((0, top, image_width, level_height)).copy()
    result = pygame.Surface((level_width, level_height))
    x = 0
    flipped = False
    while x < level_width:
        tile = pygame.transform.flip(base, True, False) if flipped else base
        result.blit(tile, (x, 0))
        x += image_width
        flipped = not flipped
    return result


__all__ = [
    "BackgroundLayer",
    "LevelBackground",
    "MAX_UPSCALE",
    "clear_background_cache",
    "load_stage_background",
    "resolve_background_path",
]
