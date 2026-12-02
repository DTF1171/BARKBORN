"""Gestor de audio procedural y archivos WAV de BARKBORN.

Genera efectos de sonido retro/cartoon en `assets/sounds/` si no existen y los
reproduce mediante `pygame.mixer`, degradando en silencio cuando no hay
dispositivo de audio o durante pruebas headless (`SDL_AUDIODRIVER=dummy`).
"""

from __future__ import annotations

from array import array
import math
from pathlib import Path
import wave

import pygame

SAMPLE_RATE = 22050
PROJECT_ROOT = Path(__file__).resolve().parents[2]
SOUNDS_DIR = PROJECT_ROOT / "assets" / "sounds"


def _synthesize_sweep_pcm(
    f_start: float,
    f_end: float,
    duration: float,
    volume: float,
) -> bytes:
    total = max(1, int(SAMPLE_RATE * duration))
    buf = array("h")
    phase = 0.0
    for i in range(total):
        t = i / total
        freq = f_start + (f_end - f_start) * t
        env = (1.0 - t) * volume
        phase += math.tau * freq / SAMPLE_RATE
        sample = int(math.sin(phase) * 32767 * env)
        buf.append(max(-32767, min(32767, sample)))
    return buf.tobytes()


def _synthesize_chord_pcm(
    freqs: tuple[float, ...],
    duration: float,
    volume: float,
) -> bytes:
    total = max(1, int(SAMPLE_RATE * duration))
    buf = array("h")
    n = max(1, len(freqs))
    for i in range(total):
        t = i / total
        idx = min(n - 1, int(t * n))
        f = freqs[idx]
        env = (1.0 - t * 0.65) * volume
        val = (
            math.sin(math.tau * f * (i / SAMPLE_RATE)) * 0.75
            + math.sin(math.tau * (f * 1.5) * (i / SAMPLE_RATE)) * 0.25
        )
        sample = int(val * 32767 * env)
        buf.append(max(-32767, min(32767, sample)))
    return buf.tobytes()


def ensure_sound_assets() -> dict[str, Path]:
    """Garantiza que los efectos WAV existan en ``assets/sounds/``."""
    specs: dict[str, bytes] = {
        "sfx_jump.wav": _synthesize_sweep_pcm(240.0, 620.0, 0.12, 0.28),
        "sfx_shoot.wav": _synthesize_sweep_pcm(760.0, 190.0, 0.08, 0.25),
        "sfx_hit.wav": _synthesize_sweep_pcm(190.0, 82.0, 0.16, 0.32),
        "sfx_pickup.wav": _synthesize_chord_pcm((523.25, 659.25, 783.99), 0.16, 0.26),
        "sfx_ability.wav": _synthesize_chord_pcm((440.0, 554.37, 659.25), 0.24, 0.28),
        "sfx_clear.wav": _synthesize_chord_pcm((523.25, 659.25, 783.99, 1046.5), 0.36, 0.30),
    }
    paths: dict[str, Path] = {}
    try:
        SOUNDS_DIR.mkdir(parents=True, exist_ok=True)
        for filename, pcm in specs.items():
            path = SOUNDS_DIR / filename
            paths[filename] = path
            if not path.is_file():
                with wave.open(str(path), "wb") as wf:
                    wf.setnchannels(1)
                    wf.setsampwidth(2)
                    wf.setframerate(SAMPLE_RATE)
                    wf.writeframes(pcm)
    except OSError:
        pass
    return paths


class SoundManager:
    """Administra la reproducción de efectos de sonido del juego."""

    def __init__(self) -> None:
        self.enabled = True
        self._available = False
        self._sounds: dict[str, pygame.mixer.Sound] = {}
        self._setup()

    def _setup(self) -> None:
        paths = ensure_sound_assets()
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(
                    frequency=SAMPLE_RATE,
                    size=-16,
                    channels=1,
                    buffer=512,
                )
            self._available = pygame.mixer.get_init() is not None
        except pygame.error:
            self._available = False
            return

        if not self._available:
            return

        mapping = {
            "jump": "sfx_jump.wav",
            "shoot": "sfx_shoot.wav",
            "hit": "sfx_hit.wav",
            "pickup": "sfx_pickup.wav",
            "ability": "sfx_ability.wav",
            "clear": "sfx_clear.wav",
        }
        for key, filename in mapping.items():
            path = paths.get(filename)
            try:
                if path is not None and path.is_file():
                    self._sounds[key] = pygame.mixer.Sound(str(path))
            except pygame.error:
                continue

    def play(self, name: str) -> None:
        """Reproduce el sonido ``name`` si el mezclador está disponible."""
        if not self.enabled or not self._available:
            return
        sound = self._sounds.get(name)
        if sound is not None:
            try:
                sound.play()
            except pygame.error:
                pass


_AUDIO: SoundManager | None = None


def get_audio() -> SoundManager:
    """Devuelve la instancia singleton del gestor de audio."""
    global _AUDIO
    if _AUDIO is None:
        _AUDIO = SoundManager()
    return _AUDIO
