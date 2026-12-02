"""Escena jugable: campaña, entrada, pausa, HUD y guardado de récords."""

from __future__ import annotations

import pygame

from scenes.scene import SESSION, Scene, SceneCommand, SceneName
from systems.input_state import InputState
from systems.score_storage import save_score
from ui import theme
from ui.hud import HUD
from world.game_world import GameWorld, WorldState
from world.level_loader import level_count

KINDS = ("apolo", "luna")
CONFIRM_KEYS = (
    pygame.K_RETURN,
    pygame.K_KP_ENTER,
    pygame.K_SPACE,
)
# Espacio y W/flecha arriba saltan; así el salto no depende de una sola tecla
# ni se pierde cuando el jugador mueve y salta a la vez.
JUMP_KEYS = (
    pygame.K_SPACE,
    pygame.K_w,
    pygame.K_UP,
)


class GameScene(Scene):
    """Conecta el teclado con la simulación y dibuja la interfaz."""

    def __init__(self) -> None:
        self._world = GameWorld(0)
        self._hud = HUD()
        self._jump_pending = False
        self._ability_pending = False
        self._select_index = 0
        self._paused = False
        self._campaign_complete = False
        self._score_saved = False
        self._last_state = self._world.state

    # ------------------------------------------------------------------
    # Ciclo de escena
    # ------------------------------------------------------------------
    def on_enter(self) -> None:
        level = max(0, min(level_count() - 1, SESSION.start_level))
        if self._world.level_index != level:
            self._world = GameWorld(level)
        else:
            self._world.reset()
        self._hud.reset()
        self._jump_pending = False
        self._ability_pending = False
        self._select_index = 0
        self._paused = False
        self._campaign_complete = False
        self._score_saved = False
        self._last_state = self._world.state

    def handle_event(self, event: pygame.event.Event) -> SceneCommand | None:
        if self._world.state is WorldState.SELECT:
            if event.type == pygame.MOUSEMOTION:
                self._select_index = 0 if event.pos[0] < theme.WINDOW_WIDTH // 2 else 1
                return None
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self._select_index = 0 if event.pos[0] < theme.WINDOW_WIDTH // 2 else 1
                self._start(KINDS[self._select_index])
                return None
        if event.type != pygame.KEYDOWN:
            return None

        if event.key == pygame.K_ESCAPE:
            return SceneCommand.change(SceneName.MAIN_MENU)

        state = self._world.state
        if state is WorldState.SELECT:
            return self._handle_select(event)
        if self._campaign_complete:
            return self._handle_victory(event)
        if state in (WorldState.PLAYING, WorldState.CLEARED):
            return self._handle_playing(event)
        if state is WorldState.LEVEL_COMPLETE:
            return self._handle_level_complete(event)
        if state is WorldState.DEAD:
            return self._handle_dead(event)
        return None

    def _handle_select(self, event: pygame.event.Event) -> SceneCommand | None:
        if event.key in (pygame.K_LEFT, pygame.K_a):
            self._select_index = 0
        elif event.key in (pygame.K_RIGHT, pygame.K_d):
            self._select_index = 1
        elif event.key in (pygame.K_1, pygame.K_KP1):
            self._start("apolo")
        elif event.key in (pygame.K_2, pygame.K_KP2):
            self._start("luna")
        elif event.key in CONFIRM_KEYS:
            self._start(KINDS[self._select_index])
        return None

    def _handle_playing(self, event: pygame.event.Event) -> SceneCommand | None:
        if event.key == pygame.K_p:
            self._paused = not self._paused
            return None
        if event.key == pygame.K_r:
            self._restart_level()
            return None
        if self._paused:
            return None
        if event.key in JUMP_KEYS:
            self._jump_pending = True
        elif event.key == pygame.K_e:
            self._ability_pending = True
        return None

    def _handle_level_complete(
        self, event: pygame.event.Event
    ) -> SceneCommand | None:
        if event.key in CONFIRM_KEYS:
            self._advance_level()
        elif event.key == pygame.K_r:
            self._restart_level()
        return None

    def _handle_dead(self, event: pygame.event.Event) -> SceneCommand | None:
        if event.key == pygame.K_r:
            self._restart_level()
        elif event.key in CONFIRM_KEYS:
            return SceneCommand.change(SceneName.SCORES)
        return None

    def _handle_victory(self, event: pygame.event.Event) -> SceneCommand | None:
        if event.key in CONFIRM_KEYS:
            return SceneCommand.change(SceneName.SCORES)
        if event.key == pygame.K_r:
            SESSION.start_level = 0
            self._world = GameWorld(0)
            self._world.reset()
            self._hud.reset()
            self._select_index = 0
            self._paused = False
            self._campaign_complete = False
            self._score_saved = False
            self._last_state = self._world.state
        return None

    # ------------------------------------------------------------------
    # Acciones
    # ------------------------------------------------------------------
    def _start(self, kind: str) -> None:
        self._world.start(kind)
        self._jump_pending = False
        self._ability_pending = False
        self._paused = False
        self._score_saved = False
        self._last_state = self._world.state

    def _restart_level(self) -> None:
        self._world.restart()
        self._jump_pending = False
        self._ability_pending = False
        self._paused = False
        self._score_saved = False
        self._last_state = self._world.state

    def _advance_level(self) -> None:
        if self._world.next_level():
            self._jump_pending = False
            self._ability_pending = False
            self._paused = False
            self._score_saved = False
            self._last_state = self._world.state
            return
        self._campaign_complete = True
        self._save_run("CAMPAÑA COMPLETADA")

    def _save_run(self, outcome: str) -> None:
        if self._score_saved:
            return
        world = self._world
        save_score(
            score=world.score,
            time_seconds=world.elapsed,
            level_reached=world.level_index + 1,
            companion=world.selected_kind,
            outcome=outcome,
        )
        SESSION.last_score = world.score
        SESSION.last_time = world.elapsed
        SESSION.last_outcome = outcome
        self._score_saved = True

    # ------------------------------------------------------------------
    # Actualización
    # ------------------------------------------------------------------
    def update(self, dt: float, intent: InputState | None = None) -> None:
        if intent is None:
            intent = InputState(
                move_axis=self._read_axis(),
                jump_pressed=self._jump_pending,
                shoot=self._read_shoot(),
                ability_pressed=self._ability_pending,
            )
            self._jump_pending = False
            self._ability_pending = False

        if self._paused or self._campaign_complete:
            return

        self._world.update(dt, intent)
        self._sync_state()

    def _sync_state(self) -> None:
        state = self._world.state
        if state is WorldState.DEAD and not self._score_saved:
            self._save_run("DERROTA")
        self._last_state = state

    @staticmethod
    def _read_axis() -> float:
        keys = pygame.key.get_pressed()
        izquierda = keys[pygame.K_a] or keys[pygame.K_LEFT]
        derecha = keys[pygame.K_d] or keys[pygame.K_RIGHT]
        return (1.0 if derecha else 0.0) - (1.0 if izquierda else 0.0)

    @staticmethod
    def _read_shoot() -> bool:
        return bool(pygame.key.get_pressed()[pygame.K_j])

    # ------------------------------------------------------------------
    # Dibujo
    # ------------------------------------------------------------------
    def draw(self, surface: pygame.Surface) -> None:
        self._world.draw(surface)
        state = self._world.state

        if state is WorldState.SELECT:
            level = self._world.level
            self._hud.draw_companion_select(
                surface,
                self._select_index,
                f"{level.name} · {level.subtitle}",
            )
            return

        self._hud.draw(surface, self._world)

        if self._campaign_complete:
            self._hud.draw_message(
                surface,
                "¡CAMPAÑA COMPLETADA!",
                (255, 214, 122),
                f"{self._world.score} puntos · {self._format_time(self._world.elapsed)}",
                "ENTER: VER PUNTAJES     ESC: MENÚ     R: NUEVA PARTIDA",
            )
        elif self._paused:
            self._hud.draw_message(
                surface,
                "PAUSA",
                (206, 244, 255),
                "La aventura puede esperar.",
                "P: CONTINUAR     R: REINICIAR NIVEL     ESC: MENÚ",
            )
        elif state is WorldState.LEVEL_COMPLETE:
            self._hud.draw_message(
                surface,
                "NIVEL COMPLETADO",
                (140, 240, 190),
                f"{self._world.level.name} · {self._world.score} puntos · "
                f"{self._format_time(self._world.elapsed)}",
                "ENTER: CONTINUAR     R: REINTENTAR     ESC: MENÚ",
            )
        elif state is WorldState.DEAD:
            self._hud.draw_message(
                surface,
                "DERROTADA",
                (236, 96, 86),
                f"Puntaje final: {self._world.score} · "
                f"{self._format_time(self._world.elapsed)}",
                "R: REINTENTAR     ENTER: PUNTAJES     ESC: MENÚ",
            )

    @staticmethod
    def _format_time(seconds: float) -> str:
        total = max(0, int(round(seconds)))
        return f"{total // 60:02d}:{total % 60:02d}"
