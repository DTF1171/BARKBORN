"""HUD limpio de BARKBORN: cristal, retratos, corazones y telemetría compacta."""

from __future__ import annotations

import pygame

from entities.companion import (
    ABILITY_COOLDOWN,
    COMPANION_ORDER,
    PROFILES,
    draw_companion_icon,
)
from systems import graphics
from ui import theme
from ui.assets import (
    PROFILE_DAHIANA,
    load_circular_portrait,
    load_screen_background,
)
from ui.components import (
    bolt_icon,
    clock_icon,
    coin_icon,
    heart_icon,
    skull_icon,
)
from ui.text import render_text

PLAYER_PANEL = pygame.Rect(12, 12, 246, 62)
STATS_PANEL = pygame.Rect(626, 12, 162, 70)
COMPANION_PANEL = pygame.Rect(12, 376, 236, 62)

CONTROLS = (
    "A/D  Mover",
    "ESPACIO  Saltar",
    "J  Disparar",
    "E  Habilidad",
    "P  Pausa",
    "ESC  Menú",
)

WHITE = (247, 249, 250)
MUTED = (177, 190, 198)
CYAN = (128, 225, 249)
GOLD = (255, 211, 93)
ORANGE = (255, 177, 99)


def _portrait(kind: str, size: int = 96) -> pygame.Surface:
    """Retrato procedural de respaldo para los compañeros y Dahiana."""
    surf = pygame.Surface((96, 96), pygame.SRCALPHA)
    if kind == "dahiana":
        pygame.draw.circle(surf, (34, 108, 148), (48, 48), 46)
        pygame.draw.circle(surf, (58, 148, 188), (48, 42), 40)
        pygame.draw.ellipse(surf, (58, 36, 28), (10, 16, 76, 84))
        pygame.draw.ellipse(surf, (44, 26, 20), (14, 40, 68, 60))
        pygame.draw.circle(surf, (216, 166, 122), (48, 52), 26)
        pygame.draw.ellipse(surf, (58, 36, 28), (20, 18, 56, 34))
        pygame.draw.ellipse(surf, (250, 250, 246), (32, 46, 13, 10))
        pygame.draw.ellipse(surf, (250, 250, 246), (53, 46, 13, 10))
        pygame.draw.circle(surf, (52, 34, 26), (39, 51), 5)
        pygame.draw.circle(surf, (52, 34, 26), (59, 51), 5)
        pygame.draw.arc(surf, (166, 84, 66), (38, 60, 22, 16), 3.4, 5.9, 2)
        pygame.draw.ellipse(surf, (168, 44, 38), (18, 76, 60, 18))
    elif kind == "apolo":
        pygame.draw.circle(surf, (32, 96, 140), (48, 48), 46)
        pygame.draw.circle(surf, (86, 158, 196), (48, 40), 38)
        pygame.draw.polygon(surf, (204, 176, 132), [(20, 40), (14, 6), (42, 28)])
        pygame.draw.polygon(surf, (204, 176, 132), [(76, 40), (82, 6), (54, 28)])
        pygame.draw.circle(surf, (228, 208, 170), (48, 52), 30)
        pygame.draw.ellipse(surf, (250, 246, 236), (30, 48, 36, 30))
        pygame.draw.circle(surf, (34, 30, 30), (38, 46), 4)
        pygame.draw.circle(surf, (34, 30, 30), (58, 46), 4)
        pygame.draw.ellipse(surf, (48, 38, 38), (42, 60, 12, 9))
        pygame.draw.ellipse(surf, (226, 108, 120), (44, 76, 10, 10))
        pygame.draw.rect(surf, (46, 108, 190), (24, 84, 48, 14), border_radius=4)
    else:
        pygame.draw.circle(surf, (34, 58, 72), (48, 48), 46)
        pygame.draw.circle(surf, (54, 88, 104), (48, 40), 38)
        pygame.draw.ellipse(surf, (42, 40, 46), (18, 26, 24, 40))
        pygame.draw.ellipse(surf, (42, 40, 46), (54, 26, 24, 40))
        pygame.draw.circle(surf, (46, 44, 52), (48, 52), 30)
        pygame.draw.ellipse(surf, (78, 76, 86), (32, 60, 32, 26))
        pygame.draw.circle(surf, (30, 28, 34), (38, 46), 4)
        pygame.draw.circle(surf, (30, 28, 34), (58, 46), 4)
        pygame.draw.ellipse(surf, (20, 18, 22), (42, 58, 12, 9))
        pygame.draw.ellipse(surf, (196, 44, 38), (20, 80, 56, 16))

    mascara = pygame.Surface((96, 96), pygame.SRCALPHA)
    pygame.draw.circle(mascara, (255, 255, 255, 255), (48, 48), 45)
    surf.blit(mascara, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    if size != 96:
        surf = pygame.transform.smoothscale(surf, (size, size))
    return surf


def _glass_panel(
    size: tuple[int, int],
    *,
    fill: tuple[int, int, int, int] = (10, 17, 23, 198),
    border: tuple[int, int, int, int] = (255, 255, 255, 48),
    radius: int = 18,
) -> pygame.Surface:
    """Panel translúcido plano con una luz superior y una línea fina."""
    surf = pygame.Surface(size, pygame.SRCALPHA)
    rect = surf.get_rect()
    pygame.draw.rect(surf, fill, rect, border_radius=radius)
    pygame.draw.line(
        surf,
        (255, 255, 255, 28),
        (radius, 1),
        (rect.width - radius, 1),
        1,
    )
    pygame.draw.rect(surf, border, rect, 1, border_radius=radius)
    return surf


def _circle_frame(surface: pygame.Surface, center: tuple[int, int], radius: int) -> None:
    pygame.draw.circle(surface, (10, 17, 23), center, radius + 2, 1)
    pygame.draw.circle(surface, (255, 255, 255), center, radius + 1, 1)


class HUD:
    """Presenta el estado del mundo; nunca modifica sus reglas ni valores."""

    def __init__(self) -> None:
        self._font_tiny = pygame.font.Font(None, 12)
        self._font_small = pygame.font.Font(None, 15)
        self._font_body = pygame.font.Font(None, 18)
        self._font_value = pygame.font.Font(None, 23)
        self._font_title = pygame.font.Font(None, 46)

        self._dahiana = load_circular_portrait(PROFILE_DAHIANA, 44)
        if self._dahiana is None:
            self._dahiana = _portrait("dahiana", 44)
        self._portraits = {
            "apolo": _portrait("apolo", 40),
            "luna": _portrait("luna", 40),
        }
        self._select_portraits = {
            "apolo": _portrait("apolo", 112),
            "luna": _portrait("luna", 112),
        }

        self._heart_full = heart_icon(True, 18)
        self._heart_empty = heart_icon(False, 18)
        self._skull = skull_icon(18)
        self._coin = coin_icon(16)
        self._clock = clock_icon(14, MUTED)
        self._bolt = bolt_icon(14)

        self._player_panel = _glass_panel(PLAYER_PANEL.size)
        self._stats_panel = _glass_panel(STATS_PANEL.size)
        self._companion_panel = _glass_panel(COMPANION_PANEL.size)
        self._message_panel = _glass_panel(
            (500, 164), fill=(9, 15, 21, 238), radius=22
        )
        self._message_veil = pygame.Surface(theme.WINDOW_SIZE, pygame.SRCALPHA)
        self._message_veil.fill((3, 8, 12, 176))

        self._name = render_text(self._font_body, "DAHIANA", WHITE)
        self._enemies_label = render_text(self._font_tiny, "ENEMIGOS", MUTED)
        self._controls = self._build_controls()
        self._banner_cache: dict[str, pygame.Surface] = {}

        self._select_background = load_screen_background(
            "companion_select", theme.WINDOW_SIZE
        )
        self._select_panels = {
            kind: _glass_panel((364, 54), fill=(8, 16, 22, 218), radius=16)
            for kind in COMPANION_ORDER
        }
        self._select_text: dict[str, dict[str, pygame.Surface]] = {}
        for kind in COMPANION_ORDER:
            perfil = PROFILES[kind]
            self._select_text[kind] = {
                "name": render_text(self._font_body, perfil.name, WHITE),
                "ability": render_text(self._font_small, perfil.ability, CYAN),
                "description": render_text(
                    self._font_tiny, perfil.description, MUTED
                ),
            }
        self._select_footer = self._hint_panel(
            "A/D o FLECHAS  ELEGIR     ENTER / ESPACIO  CONFIRMAR     ESC  MENÚ",
            self._font_small,
        )
        self._select_level_cache: dict[str, pygame.Surface] = {}
        self._message_hint = render_text(
            self._font_small, "R: REINTENTAR      ESC: MENÚ", MUTED
        )

        self._cooldown_cache: dict[tuple[str, str], pygame.Surface] = {}
        self._enemies_cache: dict[int, pygame.Surface] = {}
        self._score_cache: dict[int, pygame.Surface] = {}
        self._time_cache: dict[int, pygame.Surface] = {}

    # ------------------------------------------------------------------
    # Elementos estáticos
    # ------------------------------------------------------------------
    @staticmethod
    def _hint_panel(text: str, font: pygame.font.Font) -> pygame.Surface:
        imagen = render_text(font, text, WHITE)
        panel = _glass_panel(
            (imagen.get_width() + 26, 28),
            fill=(7, 13, 18, 202),
            radius=14,
        )
        panel.blit(imagen, imagen.get_rect(center=panel.get_rect().center))
        return panel

    def _build_controls(self) -> pygame.Surface:
        chips = []
        for texto in CONTROLS:
            imagen = render_text(self._font_tiny, texto, (226, 234, 238))
            chip = _glass_panel(
                (imagen.get_width() + 16, 26),
                fill=(8, 14, 19, 176),
                border=(255, 255, 255, 34),
                radius=13,
            )
            chip.blit(imagen, imagen.get_rect(center=chip.get_rect().center))
            chips.append(chip)
        total = sum(chip.get_width() for chip in chips) + (len(chips) - 1) * 6
        surf = pygame.Surface((total, 26), pygame.SRCALPHA)
        x = 0
        for chip in chips:
            surf.blit(chip, (x, 0))
            x += chip.get_width() + 6
        return surf

    def reset(self) -> None:
        self._cooldown_cache.clear()
        self._enemies_cache.clear()
        self._score_cache.clear()
        self._time_cache.clear()

    # ------------------------------------------------------------------
    # HUD durante la partida
    # ------------------------------------------------------------------
    def draw(self, surface: pygame.Surface, world: object) -> None:
        self._draw_player(surface, world)
        self._draw_stats(surface, world)
        self._draw_companion(surface, world)
        surface.blit(self._controls, (252, theme.WINDOW_HEIGHT - 38))
        self._draw_banner(surface, world)

    def _draw_player(self, surface: pygame.Surface, world: object) -> None:
        surface.blit(self._player_panel, PLAYER_PANEL.topleft)
        surface.blit(self._dahiana, (18, 18))
        _circle_frame(surface, (40, 40), 22)
        surface.blit(self._name, (72, 18))

        player = world.player  # type: ignore[attr-defined]
        for indice in range(5):
            icono = self._heart_full if indice < player.health else self._heart_empty
            surface.blit(icono, (72 + indice * 20, 43))

        if player.rapid_timer > 0.0:  # type: ignore[attr-defined]
            surface.blit(self._bolt, (PLAYER_PANEL.right - 26, PLAYER_PANEL.y + 11))

    def _draw_stats(self, surface: pygame.Surface, world: object) -> None:
        surface.blit(self._stats_panel, STATS_PANEL.topleft)
        surface.blit(self._skull, (636, 20))
        surface.blit(self._enemies_label, (661, 21))

        restantes = world.enemies_remaining  # type: ignore[attr-defined]
        numero = self._enemies_cache.get(restantes)
        if numero is None:
            numero = render_text(self._font_value, f"{restantes:02d}", WHITE)
            self._enemies_cache[restantes] = numero
        surface.blit(numero, (STATS_PANEL.right - numero.get_width() - 12, 17))

        pygame.draw.line(
            surface, (255, 255, 255, 44), (638, 46), (776, 46), 1
        )
        surface.blit(self._coin, (638, 53))
        score = int(world.score)  # type: ignore[attr-defined]
        marcador = self._score_cache.get(score)
        if marcador is None:
            marcador = render_text(self._font_body, f"{score:,}".replace(",", "."), GOLD)
            self._score_cache[score] = marcador
        surface.blit(marcador, (660, 52))

        segundos = int(world.elapsed)  # type: ignore[attr-defined]
        reloj = self._time_cache.get(segundos)
        if reloj is None:
            reloj = render_text(
                self._font_small,
                f"{segundos // 60:02d}:{segundos % 60:02d}",
                MUTED,
            )
            self._time_cache[segundos] = reloj
        surface.blit(self._clock, (724, 55))
        surface.blit(reloj, (743, 53))

    def _draw_companion(self, surface: pygame.Surface, world: object) -> None:
        surface.blit(self._companion_panel, COMPANION_PANEL.topleft)
        companion = world.companion  # type: ignore[attr-defined]
        if companion is None:
            return

        kind = companion.kind  # type: ignore[attr-defined]
        surface.blit(self._portraits[kind], (18, 387))
        _circle_frame(surface, (38, 407), 20)
        nombre = self._select_text[kind]["name"]
        surface.blit(nombre, (66, 383))
        habilidad = self._select_text[kind]["ability"]
        surface.blit(habilidad, (66, 404))

        restante = companion.cooldown_remaining  # type: ignore[attr-defined]
        listo = restante <= 0.0
        estado = "E · LISTO" if listo else f"{restante:.1f} s"
        clave = (kind, estado)
        texto = self._cooldown_cache.get(clave)
        if texto is None:
            texto = render_text(
                self._font_tiny, estado, CYAN if listo else ORANGE
            )
            self._cooldown_cache[clave] = texto
        surface.blit(texto, (COMPANION_PANEL.right - texto.get_width() - 10, 386))

        color = CYAN if listo else ORANGE
        barra = pygame.Rect(66, 425, 164, 4)
        pygame.draw.rect(surface, (56, 66, 72), barra, border_radius=2)
        proporcion = 1.0 if listo else 1.0 - restante / ABILITY_COOLDOWN
        pygame.draw.rect(
            surface,
            color,
            (barra.x, barra.y, max(1, int(barra.width * proporcion)), barra.height),
            border_radius=2,
        )

    def _draw_banner(self, surface: pygame.Surface, world: object) -> None:
        texto = getattr(world, "banner_text", "")
        timer = getattr(world, "banner_timer", 0.0)
        if not texto or timer <= 0.0:
            return
        if texto not in self._banner_cache:
            imagen = render_text(self._font_body, texto, WHITE)
            panel = _glass_panel(
                (imagen.get_width() + 30, 36),
                fill=(8, 15, 21, 214),
                radius=18,
            )
            panel.blit(imagen, imagen.get_rect(center=panel.get_rect().center))
            self._banner_cache[texto] = panel
        panel = self._banner_cache[texto].copy()
        panel.set_alpha(int(255 * min(1.0, timer / 0.5)))
        surface.blit(panel, panel.get_rect(center=(400, 106)))

    # ------------------------------------------------------------------
    # Selección de compañero con la ilustración oficial
    # ------------------------------------------------------------------
    def draw_companion_select(
        self, surface: pygame.Surface, index: int, level_name: str = ""
    ) -> None:
        if self._select_background.available:
            surface.blit(self._select_background.surface, (0, 0))
        else:
            surface.fill((9, 20, 28))
            for indice, kind in enumerate(COMPANION_ORDER):
                surface.blit(
                    self._select_portraits[kind],
                    self._select_portraits[kind].get_rect(
                        center=(200 + indice * 400, 216)
                    ),
                )

        if level_name:
            if level_name not in self._select_level_cache:
                self._select_level_cache[level_name] = self._hint_panel(
                    level_name, self._font_small
                )
            nivel = self._select_level_cache[level_name]
            surface.blit(nivel, nivel.get_rect(center=(400, 78)))

        for indice, kind in enumerate(COMPANION_ORDER):
            rect = pygame.Rect(18 + indice * 400, 368, 364, 54)
            surface.blit(self._select_panels[kind], rect.topleft)
            seleccionado = indice == index
            if seleccionado:
                pygame.draw.rect(surface, GOLD, rect, 2, border_radius=16)
                pygame.draw.circle(surface, GOLD, (rect.right - 16, rect.y + 14), 5)
                pygame.draw.circle(surface, (72, 52, 16), (rect.right - 16, rect.y + 14), 2)
            textos = self._select_text[kind]
            surface.blit(textos["name"], (rect.x + 14, rect.y + 7))
            surface.blit(textos["ability"], (rect.x + 82, rect.y + 8))
            surface.blit(textos["description"], (rect.x + 14, rect.y + 31))

        surface.blit(
            self._select_footer,
            self._select_footer.get_rect(center=(400, 436)),
        )
        if not self._select_background.available:
            aviso = render_text(
                self._font_tiny, self._select_background.aviso, (255, 224, 150)
            )
            surface.blit(aviso, (12, 10))

    # ------------------------------------------------------------------
    # Overlays de pausa y resultados
    # ------------------------------------------------------------------
    def draw_message(
        self,
        surface: pygame.Surface,
        title: str,
        color: tuple[int, int, int],
        subtitle: str = "",
        hint: str = "",
    ) -> None:
        surface.blit(self._message_veil, (0, 0))
        rect = self._message_panel.get_rect(center=(400, 218))
        surface.blit(self._message_panel, rect.topleft)

        texto = render_text(self._font_title, title, color)
        surface.blit(texto, texto.get_rect(center=(400, rect.y + 44)))
        if subtitle:
            sub = render_text(self._font_body, subtitle, WHITE)
            surface.blit(sub, sub.get_rect(center=(400, rect.y + 92)))
        pista = (
            render_text(self._font_small, hint, MUTED)
            if hint
            else self._message_hint
        )
        surface.blit(pista, pista.get_rect(center=(400, rect.y + 134)))

    def draw_ability_toast(self, surface: pygame.Surface, text: str, color) -> None:
        panel = self._hint_panel(text, self._font_body)
        surface.blit(panel, panel.get_rect(center=(400, 116)))


__all__ = ["HUD", "draw_companion_icon", "graphics"]
