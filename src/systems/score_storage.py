"""Persistencia JSON de puntajes, tiempos y progreso de campaña."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SCORES_PATH = PROJECT_ROOT / "data" / "scores.json"
MAX_RECORDS = 10


@dataclass(frozen=True)
class ScoreRecord:
    """Registro persistente de una partida en ``data/scores.json``."""

    score: int
    time_seconds: float
    level_reached: int
    companion: str
    outcome: str
    date: str


def load_scores(path: Path | None = None) -> list[ScoreRecord]:
    """Carga los mejores puntajes ordenados por puntaje descendente y menor tiempo."""
    archivo = path or DEFAULT_SCORES_PATH
    if not archivo.is_file():
        return []
    try:
        raw = json.loads(archivo.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []

    items = raw.get("records", []) if isinstance(raw, dict) else []
    records: list[ScoreRecord] = []
    for item in items:
        if not isinstance(item, dict):
            continue
        try:
            records.append(
                ScoreRecord(
                    score=int(item.get("score", 0)),
                    time_seconds=round(float(item.get("time_seconds", 0.0)), 2),
                    level_reached=int(item.get("level_reached", 1)),
                    companion=str(item.get("companion", "APOLO")).upper(),
                    outcome=str(item.get("outcome", "VICTORIA")).upper(),
                    date=str(item.get("date", "2026-12-02")),
                )
            )
        except (TypeError, ValueError):
            continue

    records.sort(key=lambda r: (-r.score, r.time_seconds))
    return records[:MAX_RECORDS]


def save_score(
    score: int,
    time_seconds: float,
    level_reached: int,
    companion: str,
    outcome: str = "VICTORIA",
    path: Path | None = None,
) -> list[ScoreRecord]:
    """Guarda un nuevo puntaje de forma persistente en JSON y devuelve el ranking."""
    archivo = path or DEFAULT_SCORES_PATH
    records = load_scores(archivo)
    nuevo = ScoreRecord(
        score=max(0, int(score)),
        time_seconds=round(max(0.0, float(time_seconds)), 2),
        level_reached=max(1, int(level_reached)),
        companion=str(companion).upper(),
        outcome=str(outcome).upper(),
        date=datetime.now().strftime("%Y-%m-%d %H:%M"),
    )
    records.append(nuevo)
    records.sort(key=lambda r: (-r.score, r.time_seconds))
    records = records[:MAX_RECORDS]

    temporal = archivo.with_name(archivo.name + ".tmp")
    try:
        archivo.parent.mkdir(parents=True, exist_ok=True)
        payload = {"records": [asdict(r) for r in records]}
        temporal.write_text(
            json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        # Reemplazo atómico: un fallo a mitad de escritura no corrompe el récord.
        temporal.replace(archivo)
    except OSError:
        try:
            temporal.unlink(missing_ok=True)
        except OSError:
            pass

    return records
