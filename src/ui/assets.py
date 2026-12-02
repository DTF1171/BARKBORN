"""Carga centralizada, caché y escalado de imágenes de interfaz.

Todas las escenas piden aquí sus fondos. La primera vez se lee el archivo y se
escala; a partir de ahí se reutiliza la superficie cacheada. Si un recurso falta
o no se puede leer, se devuelve un fondo ilustrado de respaldo y el juego sigue
funcionando.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pygame

from ui import theme

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCREENS_DIR = PROJECT_ROOT / "assets" / "images" / "screens"
PROFILE_DAHIANA = PROJECT_ROOT / "assets" / "images" / "profile_dahiana.png"

# Nombres aceptados por pantalla. Se prueban en orden: primero el PNG solicitado
# y después las variantes realmente presentes en el repositorio.
SCREEN_FILES: dict[str, tuple[str, ...]] = {
    "companion_select": (
        "apolo_luna.png",
        "apolo_luna.jpg",
        "apolo_luna.jpeg",
        "apolo_luna.webp",
    ),
    "main_menu": (
        "main_menu_bg.png",
        "main_menu_bg.jpg",
        "main_menu_bg.jpeg",
        "main_menu_bg.webp",
    ),
    "level_select": (
        "level_select_bg.png",
        "level_select_bg.jpg",
        "level_select_bg.jpeg",
        "level_select_bg.webp",
    ),
    "help": (
        "help_bg.png",
        "help_bg.jpg",
        "help_bg.jpeg",
        "help_bg.webp",
    ),
    "scores": (
        "scores_bg.png",
        "scores_bg.jpg",
        "scores_bg.jpeg",
        "scores_bg.webp",
    ),
    "credits": (
        "credits_bg.png",
        "credits_bg.jpg",
        "credits_bg.jpeg",
        "credits_bg.webp",
    ),
}

_FALLBACK_PALETTES: dict[
    str, tuple[tuple[int, int, int], tuple[int, int, int], tuple[int, int, int]]
] = {
    "main_menu": ((22, 58, 78), (7, 16, 24), (255, 214, 128)),
    "level_select": ((26, 92, 120), (8, 30, 38), (255, 226, 146)),
    "help": ((34, 84, 66), (8, 24, 24), (255, 214, 120)),
    "scores": ((48, 64, 52), (10, 20, 24), (255, 226, 150)),
    "credits": ((92, 62, 86), (16, 20, 38), (255, 196, 132)),
}


@dataclass(frozen=True)
class ScreenBackground:
    """Fondo de pantalla ya escalado y su estado de disponibilidad."""

    surface: pygame.Surface
    available: bool
    aviso: str = ""


_image_cache: dict[tuple[str, bool], pygame.Surface | None] = {}
_screen_cache: dict[tuple[str, tuple[int, int]], ScreenBackground] = {}
_thumbnail_cache: dict[tuple[str, tuple[int, int]], pygame.Surface | None] = {}
_portrait_cache: dict[tuple[str, int, tuple[int, int, int, int] | None], pygame.Surface | None] = {}


def _convert(surface: pygame.Surface, alpha: bool) -> pygame.Surface:
    """Convierte al formato de pantalla; tolera que no haya display inicializado."""
    try:
        return surface.convert_alpha() if alpha else surface.convert()
    except pygame.error:
        return surface


def load_image(path: str | Path, *, alpha: bool = False) -> pygame.Surface | None:
    """Carga una imagen una sola vez y la guarda en caché.

    Devuelve ``None`` si el archivo no existe o Pygame no puede leerlo.
    """
    clave = (str(path), alpha)
    if clave in _image_cache:
        return _image_cache[clave]

    ruta = Path(path)
    if not ruta.is_file():
        _image_cache[clave] = None
        return None

    try:
        imagen = pygame.image.load(str(ruta))
    except (pygame.error, OSError):
        _image_cache[clave] = None
        return None

    imagen = _convert(imagen, alpha)
    _image_cache[clave] = imagen
    return imagen


def cover_scale(imagen: pygame.Surface, size: tuple[int, int]) -> pygame.Surface:
    """Escala conservando la proporción y recorta el sobrante para cubrir ``size``."""
    ancho_destino = max(1, int(size[0]))
    alto_destino = max(1, int(size[1]))
    ancho, alto = imagen.get_size()
    if ancho <= 0 or alto <= 0:
        return pygame.Surface((ancho_destino, alto_destino))

    escala = max(ancho_destino / ancho, alto_destino / alto)
    destino = (
        max(1, round(ancho * escala)),
        max(1, round(alto * escala)),
    )
    escalada = pygame.transform.smoothscale(imagen, destino)
    lienzo = pygame.Surface((ancho_destino, alto_destino))
    lienzo.blit(
        escalada,
        (
            (ancho_destino - escalada.get_width()) // 2,
            (alto_destino - escalada.get_height()) // 2,
        ),
    )
    return lienzo


def load_screen_background(
    name: str,
    size: tuple[int, int] = theme.WINDOW_SIZE,
) -> ScreenBackground:
    """Devuelve el fondo de una pantalla, cacheado por nombre y tamaño."""
    clave = (name, (int(size[0]), int(size[1])))
    cacheado = _screen_cache.get(clave)
    if cacheado is not None:
        return cacheado

    for archivo in SCREEN_FILES.get(name, ()):
        imagen = load_image(SCREENS_DIR / archivo)
        if imagen is None:
            continue
        fondo = ScreenBackground(cover_scale(imagen, size), True)
        _screen_cache[clave] = fondo
        return fondo

    fondo = ScreenBackground(
        _fallback_background(name, size),
        False,
        f"No se encontró el fondo de {name}; se usa un respaldo ilustrado.",
    )
    _screen_cache[clave] = fondo
    return fondo


def load_stage_thumbnail(
    background_path: str | Path,
    size: tuple[int, int],
) -> pygame.Surface | None:
    """Carga y recorta un fondo de nivel para usarlo como miniatura de tarjeta."""
    clave = (str(background_path), (int(size[0]), int(size[1])))
    if clave in _thumbnail_cache:
        return _thumbnail_cache[clave]

    ruta = Path(background_path)
    if not ruta.is_absolute():
        ruta = PROJECT_ROOT / ruta
    imagen = load_image(ruta)
    miniatura = None if imagen is None else cover_scale(imagen, size)
    _thumbnail_cache[clave] = miniatura
    return miniatura


def load_circular_portrait(
    path: str | Path,
    size: int,
    source_rect: tuple[int, int, int, int] | None = None,
) -> pygame.Surface | None:
    """Recorta un retrato, lo escala y le aplica una máscara circular.

    ``source_rect`` permite reutilizar una ilustración amplia como retrato sin
    generar archivos derivados. Si el recurso no existe devuelve ``None``.
    """
    clave = (str(path), int(size), source_rect)
    if clave in _portrait_cache:
        return _portrait_cache[clave]

    ruta = Path(path)
    if not ruta.is_absolute():
        ruta = PROJECT_ROOT / ruta
    imagen = load_image(ruta, alpha=True)
    if imagen is None:
        _portrait_cache[clave] = None
        return None

    if source_rect is not None:
        try:
            imagen = imagen.subsurface(pygame.Rect(source_rect)).copy()
        except ValueError:
            _portrait_cache[clave] = None
            return None

    lado = max(8, int(size))
    recorte = cover_scale(imagen, (lado, lado))
    retrato = pygame.Surface((lado, lado), pygame.SRCALPHA)
    retrato.blit(recorte, (0, 0))
    mascara = pygame.Surface((lado, lado), pygame.SRCALPHA)
    pygame.draw.circle(mascara, (255, 255, 255, 255), (lado // 2, lado // 2), lado // 2 - 1)
    retrato.blit(mascara, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    _portrait_cache[clave] = retrato
    return retrato


def _fallback_background(
    name: str,
    size: tuple[int, int],
) -> pygame.Surface:
    """Fondo procedural de respaldo con la paleta de cada pantalla."""
    ancho, alto = max(1, size[0]), max(1, size[1])
    superficie = pygame.Surface((ancho, alto))
    arriba, abajo, sol = _FALLBACK_PALETTES.get(
        name,
        ((18, 40, 56), (6, 12, 18), (255, 214, 122)),
    )

    for y in range(alto):
        t = y / max(1, alto - 1)
        color = tuple(
            int(arriba[i] + (abajo[i] - arriba[i]) * t) for i in range(3)
        )
        superficie.fill(color, (0, y, ancho, 1))

    pygame.draw.circle(superficie, sol, (int(ancho * 0.82), int(alto * 0.18)), max(18, alto // 9))
    pygame.draw.circle(
        superficie,
        (255, 246, 214),
        (int(ancho * 0.82), int(alto * 0.18)),
        max(10, alto // 14),
    )

    colinas = [
        (0.0, 0.74),
        (0.18, 0.62),
        (0.36, 0.76),
        (0.54, 0.64),
        (0.72, 0.78),
        (0.9, 0.66),
        (1.0, 0.74),
    ]
    puntos = [(int(ancho * x), int(alto * y)) for x, y in colinas]
    puntos.extend([(ancho, alto), (0, alto)])
    pygame.draw.polygon(superficie, (14, 48, 52), puntos)

    puntos_2 = [(int(ancho * x), int(alto * (y + 0.1))) for x, y in colinas]
    puntos_2.extend([(ancho, alto), (0, alto)])
    pygame.draw.polygon(superficie, (9, 30, 36), puntos_2)
    return superficie


def clear_cache() -> None:
    """Vacía las cachés (útil en pruebas y al recargar recursos)."""
    _image_cache.clear()
    _screen_cache.clear()
    _thumbnail_cache.clear()
    _portrait_cache.clear()


__all__ = [
    "PROFILE_DAHIANA",
    "PROJECT_ROOT",
    "SCREENS_DIR",
    "SCREEN_FILES",
    "ScreenBackground",
    "clear_cache",
    "cover_scale",
    "load_circular_portrait",
    "load_image",
    "load_screen_background",
    "load_stage_thumbnail",
]
