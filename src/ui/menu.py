"""Componente de menú vertical navegable por teclado."""

from __future__ import annotations

import pygame

from ui import theme
from ui.text import render_text


class Menu:
    """Lista de opciones con selección circular y dibujo pre-renderizado."""

    def __init__(self, options: list[str]) -> None:
        if not options:
            raise ValueError("El menú necesita al menos una opción.")
        self.options = list(options)
        self.index = 0
        self._normal: list[pygame.Surface] = []
        self._selected: list[pygame.Surface] = []
        self._prepared = False

    @property
    def selected_item(self) -> str:
        return self.options[self.index]

    def reset(self) -> None:
        self.index = 0

    def move(self, delta: int) -> None:
        self.index = (self.index + delta) % len(self.options)

    def prepare(self, font: pygame.font.Font) -> None:
        """Pre-renderiza las etiquetas para no crear superficies por fotograma."""
        self._normal = [
            render_text(font, f"  {opcion}", theme.TEXT_COLOR)
            for opcion in self.options
        ]
        self._selected = [
            render_text(font, f"> {opcion}", theme.ACCENT_COLOR)
            for opcion in self.options
        ]
        self._prepared = True

    def draw(
        self,
        surface: pygame.Surface,
        position: tuple[int, int],
        line_height: int,
    ) -> None:
        if not self._prepared:
            raise RuntimeError("Menu.prepare() debe llamarse antes de draw().")

        x, y = position
        for indice in range(len(self.options)):
            imagen = (
                self._selected[indice]
                if indice == self.index
                else self._normal[indice]
            )
            surface.blit(imagen, (x, y + indice * line_height))
