"""Intención de entrada normalizada que consume la simulación."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class InputState:
    """Acciones solicitadas por el jugador en un fotograma."""

    move_axis: float = 0.0
    jump_pressed: bool = False
    shoot: bool = False
    ability_pressed: bool = False

    @property
    def moving(self) -> bool:
        return self.move_axis != 0.0
