"""Portada del menú y animación procedural localizada del mar."""

from __future__ import annotations

import math
from pathlib import Path

import pygame

PROJECT_ROOT = Path(__file__).resolve().parents[2]
COVER_CANDIDATES = (
    PROJECT_ROOT / "assets" / "images" / "tittle_screen.png",
    PROJECT_ROOT / "assets" / "images" / "title_screen.png",
    PROJECT_ROOT / "assets" / "images" / "tittle_screen.jpeg",
    PROJECT_ROOT / "assets" / "images" / "title_screen.jpeg",
)

# Zona amplia que contiene el mar frente a la playa. Dentro de ella, una máscara
# generada a partir de la propia portada limita las olas a los píxeles de agua,
# de modo que nunca se dibujan sobre personajes, rocas, arena o vegetación.
SEA_REGION = (0.625, 0.5436, 0.350, 0.2908)

WAVE_SPEED = 16.0  # píxeles por segundo
WAVE_COLOR = (214, 246, 255)
WAVE_CYCLES = (2.0, 2.5, 3.0, 3.5)
MASK_STEP = 2  # resolución de muestreo de la máscara de agua


class TitleBackground:
    """Carga la portada una sola vez y anima una capa de olas sobre el mar."""

    def __init__(
        self,
        size: tuple[int, int],
        blur: bool = False,
    ) -> None:
        self.size = size
        self.blur = blur
        self.surface: pygame.Surface | None = None
        self.rect = pygame.Rect(0, 0, 0, 0)
        self.disponible = False
        self.aviso = ""
        self._capa: pygame.Surface | None = None
        self._mascara: pygame.Surface | None = None
        self._mar = pygame.Rect(0, 0, 0, 0)
        self._tiempo = 0.0
        self._intensidad = 0.55 if blur else 1.0

        self._cargar()
        self._preparar_mar()

    @property
    def mar_rect(self) -> pygame.Rect:
        """Región de la ventana que contiene la animación del mar."""
        return self._mar.copy()

    @property
    def wave_position(self) -> float:
        """Desplazamiento horizontal acumulado de las olas, en píxeles."""
        return self._tiempo * WAVE_SPEED

    def _cargar(self) -> None:
        for ruta in COVER_CANDIDATES:
            if not ruta.is_file():
                continue
            try:
                imagen = pygame.image.load(str(ruta))
                try:
                    imagen = imagen.convert()
                except pygame.error:
                    pass
            except (pygame.error, OSError) as error:
                self.aviso = f"No se pudo cargar la portada: {error}"
                continue

            self.surface = self._escalar(imagen)
            if self.blur:
                self.surface = self._difuminar(self.surface)
            self.disponible = True
            self.aviso = ""
            return

        self.aviso = "No se encontró la portada; se usa un fondo sólido."

    def _escalar(self, imagen: pygame.Surface) -> pygame.Surface:
        ancho, alto = imagen.get_size()
        escala = min(self.size[0] / ancho, self.size[1] / alto)
        destino = (
            max(1, round(ancho * escala)),
            max(1, round(alto * escala)),
        )
        escalada = pygame.transform.smoothscale(imagen, destino)
        self.rect = escalada.get_rect(
            center=(self.size[0] // 2, self.size[1] // 2)
        )
        return escalada

    @staticmethod
    def _difuminar(imagen: pygame.Surface) -> pygame.Surface:
        """Aproxima un desenfoque reduciendo y volviendo a ampliar la imagen."""
        ancho, alto = imagen.get_size()
        pequena = pygame.transform.smoothscale(
            imagen, (max(1, ancho // 12), max(1, alto // 12))
        )
        return pygame.transform.smoothscale(pequena, (ancho, alto))

    def _preparar_mar(self) -> None:
        if self.surface is None:
            return

        x, y, ancho, alto = SEA_REGION
        self._mar = pygame.Rect(
            self.rect.x + round(self.rect.width * x),
            self.rect.y + round(self.rect.height * y),
            max(8, round(self.rect.width * ancho)),
            max(8, round(self.rect.height * alto)),
        )
        self._mascara = self._crear_mascara()
        self._capa = pygame.Surface(self._mar.size, pygame.SRCALPHA)
        self._pintar_olas()

    def _es_agua(self, color: pygame.Color) -> bool:
        rojo, verde, azul = color.r, color.g, color.b
        return azul > 120 and azul > rojo + 30 and verde > rojo + 20

    def _crear_mascara(self) -> pygame.Surface:
        assert self.surface is not None
        ancho, alto = self._mar.size
        ancho_muestra = max(1, ancho // MASK_STEP)
        alto_muestra = max(1, alto // MASK_STEP)
        pequena = pygame.Surface(
            (ancho_muestra, alto_muestra), pygame.SRCALPHA
        )
        pequena.fill((0, 0, 0, 0))

        origen_x = self._mar.x - self.rect.x
        origen_y = self._mar.y - self.rect.y
        superficie = self.surface
        limite_x = superficie.get_width()
        limite_y = superficie.get_height()

        for y in range(alto_muestra):
            for x in range(ancho_muestra):
                sx = min(origen_x + x * MASK_STEP, limite_x - 1)
                sy = min(origen_y + y * MASK_STEP, limite_y - 1)
                if self._es_agua(superficie.get_at((sx, sy))):
                    pequena.set_at((x, y), (255, 255, 255, 255))

        # Suavizado para que las olas se fundan con la orilla y los contornos.
        return pygame.transform.smoothscale(pequena, (ancho, alto))

    def _pintar_olas(self) -> None:
        if self._capa is None or self._mascara is None:
            return

        ancho, alto = self._capa.get_size()
        self._capa.fill((0, 0, 0, 0))
        desplazamiento = self._tiempo * WAVE_SPEED

        for indice in range(4):
            base = alto * (0.18 + indice * 0.2)
            amplitud = 2.4 + indice * 0.8
            ciclos = WAVE_CYCLES[indice]
            fase = indice * 1.7
            alfa = round((120 + indice * 28) * self._intensidad)
            puntos = []
            for x in range(0, ancho + 1, 2):
                angulo = (x / ancho) * math.tau * ciclos
                onda = math.sin(angulo - desplazamiento * 0.05 + fase)
                balanceo = math.sin(self._tiempo * 0.7 + indice) * 0.6
                puntos.append((x, base + onda * amplitud + balanceo))
            pygame.draw.lines(
                self._capa,
                (*WAVE_COLOR, alfa),
                False,
                puntos,
                1,
            )

        # Recorta la capa a los píxeles que la portada identifica como agua.
        self._capa.blit(
            self._mascara,
            (0, 0),
            special_flags=pygame.BLEND_RGBA_MULT,
        )

    def update(self, dt: float) -> None:
        if dt < 0.0:
            dt = 0.0
        self._tiempo += dt
        if self._capa is not None:
            self._pintar_olas()

    def draw(self, surface: pygame.Surface) -> None:
        if self.surface is None or self._capa is None:
            return

        surface.blit(self.surface, self.rect)

        anterior = surface.get_clip()
        surface.set_clip(self._mar)
        surface.blit(self._capa, self._mar.topleft)
        surface.set_clip(anterior)
