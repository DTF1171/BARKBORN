"""Utilidades para renderizar texto con la fuente por defecto de Pygame."""

import pygame

from ui import theme


def render_text(
    font: pygame.font.Font,
    text: str,
    color: tuple[int, int, int],
    shadow: bool = True,
) -> pygame.Surface:
    """Renderiza un texto y, opcionalmente, le añade una sombra inferior derecha."""
    principal = font.render(text, True, color)
    if not shadow:
        return principal

    sombra = font.render(text, True, theme.TEXT_SHADOW)
    resultado = pygame.Surface(
        (principal.get_width() + 2, principal.get_height() + 2),
        pygame.SRCALPHA,
    )
    resultado.blit(sombra, (2, 2))
    resultado.blit(principal, (0, 0))
    return resultado


def draw_text(
    surface: pygame.Surface,
    font: pygame.font.Font,
    text: str,
    position: tuple[int, int],
    color: tuple[int, int, int] = theme.TEXT_COLOR,
    shadow: bool = True,
) -> pygame.Rect:
    """Dibuja un texto en la posición indicada y devuelve su rectángulo."""
    rendered = render_text(font, text, color, shadow)
    return surface.blit(rendered, position)


def draw_text_centered(
    surface: pygame.Surface,
    font: pygame.font.Font,
    text: str,
    center: tuple[int, int],
    color: tuple[int, int, int] = theme.TEXT_COLOR,
    shadow: bool = True,
) -> pygame.Rect:
    """Dibuja un texto centrado en el punto indicado."""
    rendered = render_text(font, text, color, shadow)
    rect = rendered.get_rect(center=center)
    return surface.blit(rendered, rect)
