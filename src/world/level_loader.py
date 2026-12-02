"""Carga de niveles desde `niveles/*.json` con validación y valores por defecto."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
LEVELS_DIR = PROJECT_ROOT / "niveles"

LEVEL_FILES = (
    "level_01_pacifico.json",
    "level_02_amazonas.json",
    "level_03_paramo.json",
    "level_04_tatacoa.json",
)

# Fondo ilustrado por defecto para cada nivel. El JSON puede sobrescribirlo
# con la clave ``background``; si el archivo no existe, Level usa su arte
# procedural como respaldo.
LEVEL_BACKGROUNDS = (
    "assets/images/stages/stage_01_costa/background.png",
    "assets/images/stages/stage_02_amazonas/background.png",
    "assets/images/stages/stage_03_paramo/background.png",
    "assets/images/stages/stage_04_tatacoa/background.png",
)

DEFAULT_PALETTE: dict[str, tuple[int, int, int]] = {
    "sky_top": (18, 128, 224),
    "sky_bottom": (132, 214, 250),
    "sun": (255, 232, 148),
    "sun_core": (255, 250, 214),
    "mountain_far": (66, 152, 178),
    "mountain": (46, 124, 118),
    "water": (24, 158, 198),
    "water_foam": (218, 248, 255),
    "ruin_stone": (188, 172, 138),
    "ruin_shadow": (126, 114, 88),
    "foliage_mid": (54, 154, 62),
    "foliage_light": (124, 206, 68),
    "foliage_dark": (24, 88, 42),
    "platform_top": (108, 196, 54),
    "platform_top_dark": (58, 138, 38),
    "platform_body": (146, 132, 112),
    "platform_dark": (98, 86, 72),
    "platform_edge": (42, 34, 28),
}

DEFAULT_LEVEL: dict[str, Any] = {
    "id": 1,
    "name": "Costa Pacífica",
    "subtitle": "Ruinas de Bahía Solano",
    "biome": "pacifico",
    "width": 2600,
    "height": 450,
    "ground_top": 388,
    "player_spawn": [120, 342],
    "companion_spawn": [84, 362],
    "goal_rect": [2520, 308, 48, 80],
    "palette": {},
    "platforms": [
        [0, 388, 900, 62],
        [960, 388, 700, 62],
        [1720, 388, 880, 62],
        [280, 300, 170, 22],
        [520, 252, 150, 22],
        [790, 300, 150, 22],
        [1040, 292, 180, 22],
        [1270, 240, 160, 22],
        [1520, 300, 170, 22],
        [1800, 288, 180, 22],
        [2050, 232, 170, 22],
        [2300, 300, 200, 22],
    ],
    "bridges": [],
    "crates": [],
    "moving_platforms": [],
    "hazards": [],
    "checkpoints": [],
    "collectibles": [],
    "enemies": [],
}


def _as_int(value: Any, default: int) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _as_float(value: Any, default: float) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _as_rect(value: Any) -> tuple[int, int, int, int] | None:
    if not isinstance(value, (list, tuple)) or len(value) < 4:
        return None
    try:
        return (
            int(value[0]),
            int(value[1]),
            max(1, int(value[2])),
            max(1, int(value[3])),
        )
    except (TypeError, ValueError):
        return None


def normalize_level(raw: dict[str, Any] | None) -> dict[str, Any]:
    """Completa y valida los campos de un nivel cargado desde JSON."""
    data: dict[str, Any] = dict(DEFAULT_LEVEL)
    if isinstance(raw, dict):
        data.update(raw)

    width = max(800, _as_int(data.get("width"), 2600))
    height = max(450, _as_int(data.get("height"), 450))

    palette: dict[str, tuple[int, int, int]] = dict(DEFAULT_PALETTE)
    extra_palette = data.get("palette")
    if isinstance(extra_palette, dict):
        for key, value in extra_palette.items():
            if (
                isinstance(value, (list, tuple))
                and len(value) == 3
                and all(isinstance(c, (int, float)) for c in value)
            ):
                palette[str(key)] = (
                    max(0, min(255, int(value[0]))),
                    max(0, min(255, int(value[1]))),
                    max(0, min(255, int(value[2]))),
                )

    platforms = []
    for item in data.get("platforms", []):
        rect = _as_rect(item)
        if rect is not None:
            platforms.append(rect)

    crates = [r for r in (_as_rect(i) for i in data.get("crates", [])) if r]
    bridges = [r for r in (_as_rect(i) for i in data.get("bridges", [])) if r]
    hazards = [r for r in (_as_rect(i) for i in data.get("hazards", [])) if r]

    moving = []
    for item in data.get("moving_platforms", []):
        if not isinstance(item, dict):
            continue
        rect = _as_rect(item.get("rect"))
        if rect is None:
            continue
        axis = str(item.get("axis", "x")).lower()
        moving.append(
            {
                "rect": rect,
                "axis": "y" if axis == "y" else "x",
                "range": max(4, _as_int(item.get("range"), 40)),
                "speed": max(4.0, _as_float(item.get("speed"), 52.0)),
            }
        )

    checkpoints = []
    for item in data.get("checkpoints", []):
        if isinstance(item, (list, tuple)) and len(item) >= 2:
            checkpoints.append((int(item[0]), int(item[1])))

    collectibles = []
    for item in data.get("collectibles", []):
        if not isinstance(item, dict):
            continue
        kind = str(item.get("kind", "coin")).lower()
        if kind not in ("coin", "medkit", "rapid"):
            kind = "coin"
        collectibles.append(
            {
                "x": _as_int(item.get("x"), 0),
                "y": _as_int(item.get("y"), 0),
                "kind": kind,
                "value": max(0, _as_int(item.get("value"), 25)),
            }
        )

    enemies = []
    for item in data.get("enemies", []):
        if not isinstance(item, dict):
            continue
        kind = str(item.get("kind", "stalker")).lower()
        if kind not in ("stalker", "guard", "spitter", "colossus"):
            kind = "stalker"
        enemies.append(
            {
                "x": _as_int(item.get("x"), 0),
                "y": _as_int(item.get("y"), 0),
                "patrol": max(0, _as_int(item.get("patrol"), 60)),
                "kind": kind,
            }
        )

    goal = _as_rect(data.get("goal_rect")) or (
        width - 60,
        height - 130,
        48,
        80,
    )

    return {
        "id": max(1, _as_int(data.get("id"), 1)),
        "name": str(data.get("name", "BARKBORN")),
        "subtitle": str(data.get("subtitle", "")),
        "biome": str(data.get("biome", "pacifico")),
        "background": str(data.get("background", "")),
        "width": width,
        "height": height,
        "ground_top": _as_int(data.get("ground_top"), 388),
        "player_spawn": tuple(data.get("player_spawn", [120, 342])[:2]),
        "companion_spawn": tuple(data.get("companion_spawn", [84, 362])[:2]),
        "goal_rect": goal,
        "palette": palette,
        "platforms": platforms,
        "bridges": bridges,
        "crates": crates,
        "moving_platforms": moving,
        "hazards": hazards,
        "checkpoints": checkpoints,
        "collectibles": collectibles,
        "enemies": enemies,
    }


def load_level_data(index: int = 0) -> dict[str, Any]:
    """Carga el nivel ``index`` (0-based) desde `niveles/` o aplica el fallback."""
    if 0 <= index < len(LEVEL_FILES):
        path = LEVELS_DIR / LEVEL_FILES[index]
        if path.is_file():
            try:
                raw = json.loads(path.read_text(encoding="utf-8"))
                data = normalize_level(raw)
                if not data["background"]:
                    data["background"] = LEVEL_BACKGROUNDS[index]
                data["_source"] = str(path)
                return data
            except (OSError, json.JSONDecodeError):
                pass
    fallback = dict(DEFAULT_LEVEL)
    if 0 <= index < len(LEVEL_BACKGROUNDS):
        fallback["background"] = LEVEL_BACKGROUNDS[index]
    fallback["_source"] = "builtin"
    return normalize_level(fallback)


def level_count() -> int:
    """Número de niveles de la campaña."""
    return len(LEVEL_FILES)


def level_metadata() -> list[dict[str, Any]]:
    """Resumen de cada nivel para el mapa de campaña."""
    meta = []
    for index in range(level_count()):
        data = load_level_data(index)
        meta.append(
            {
                "index": index,
                "id": data["id"],
                "name": data["name"],
                "subtitle": data["subtitle"],
                "biome": data["biome"],
                "background": data["background"],
                "enemies": len(data["enemies"]),
                "collectibles": len(data["collectibles"]),
            }
        )
    return meta
