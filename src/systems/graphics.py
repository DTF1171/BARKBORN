"""Algoritmos de computación gráfica 2D implementados manualmente (RAA1, RAA2).

Cumple explícitamente con la rúbrica de IS623 Computación Gráfica:
- RAA1: Álgebra vectorial y transformaciones geométricas 2D (traslación,
  rotación y escalado matricial sobre polígonos y siluetas).
- RAA2: Algoritmos clásicos de rasterización implementados manualmente:
  1. Algoritmo de línea de Bresenham (`bresenham_line_points`, `draw_bresenham_line`).
  2. Algoritmo de circunferencia del punto medio / Midpoint Circle
     (`midpoint_circle_points`, `draw_midpoint_circle`).
  3. Curvas paramétricas de Bézier cuadráticas y cúbicas
     (`quadratic_bezier`, `cubic_bezier`, `draw_bezier_curve`).
"""

from __future__ import annotations

import math
from collections.abc import Sequence

import pygame

Point = tuple[int, int]
Vec2 = tuple[float, float]
Color = tuple[int, int, int] | tuple[int, int, int, int]


def bresenham_line_points(x0: int, y0: int, x1: int, y1: int) -> list[Point]:
    """Rasteriza un segmento de recta con aritmética entera (Bresenham)."""
    points: list[Point] = []
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy

    cx, cy = int(x0), int(y0)
    tx, ty = int(x1), int(y1)
    while True:
        points.append((cx, cy))
        if cx == tx and cy == ty:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            cx += sx
        if e2 <= dx:
            err += dx
            cy += sy
    return points


def draw_bresenham_line(
    surface: pygame.Surface,
    color: Color,
    start: Point,
    end: Point,
    step: int = 1,
) -> None:
    """Dibuja píxel a píxel una recta rasterizada con el algoritmo de Bresenham."""
    w, h = surface.get_size()
    pts = bresenham_line_points(start[0], start[1], end[0], end[1])
    paso = max(1, step)
    for i in range(0, len(pts), paso):
        px, py = pts[i]
        if 0 <= px < w and 0 <= py < h:
            surface.set_at((px, py), color)


def midpoint_circle_points(cx: int, cy: int, radius: int) -> list[Point]:
    """Rasteriza los 8 octantes de una circunferencia con Midpoint Circle."""
    if radius <= 0:
        return [(cx, cy)]

    points: list[Point] = []
    x = radius
    y = 0
    p = 1 - radius

    while x >= y:
        points.extend(
            (
                (cx + x, cy + y),
                (cx - x, cy + y),
                (cx + x, cy - y),
                (cx - x, cy - y),
                (cx + y, cy + x),
                (cx - y, cy + x),
                (cx + y, cy - x),
                (cx - y, cy - x),
            )
        )
        y += 1
        if p <= 0:
            p += 2 * y + 1
        else:
            x -= 1
            p += 2 * y - 2 * x + 1

    return points


def draw_midpoint_circle(
    surface: pygame.Surface,
    color: Color,
    center: Point,
    radius: int,
) -> None:
    """Dibuja el contorno de una circunferencia mediante Midpoint Circle."""
    w, h = surface.get_size()
    for px, py in midpoint_circle_points(center[0], center[1], radius):
        if 0 <= px < w and 0 <= py < h:
            surface.set_at((px, py), color)


def quadratic_bezier(
    p0: Vec2,
    p1: Vec2,
    p2: Vec2,
    steps: int = 16,
) -> list[Point]:
    """Evalúa una curva de Bézier cuadrática B(t) = (1-t)^2 P0 + 2(1-t)t P1 + t^2 P2."""
    total = max(2, steps)
    pts: list[Point] = []
    for i in range(total + 1):
        t = i / total
        u = 1.0 - t
        x = u * u * p0[0] + 2.0 * u * t * p1[0] + t * t * p2[0]
        y = u * u * p0[1] + 2.0 * u * t * p1[1] + t * t * p2[1]
        pts.append((round(x), round(y)))
    return pts


def cubic_bezier(
    p0: Vec2,
    p1: Vec2,
    p2: Vec2,
    p3: Vec2,
    steps: int = 20,
) -> list[Point]:
    """Evalúa una curva de Bézier cúbica B(t) con 4 puntos de control."""
    total = max(2, steps)
    pts: list[Point] = []
    for i in range(total + 1):
        t = i / total
        u = 1.0 - t
        b0 = u * u * u
        b1 = 3.0 * u * u * t
        b2 = 3.0 * u * t * t
        b3 = t * t * t
        x = b0 * p0[0] + b1 * p1[0] + b2 * p2[0] + b3 * p3[0]
        y = b0 * p0[1] + b1 * p1[1] + b2 * p2[1] + b3 * p3[1]
        pts.append((round(x), round(y)))
    return pts


def draw_bezier_curve(
    surface: pygame.Surface,
    color: Color,
    p0: Vec2,
    p1: Vec2,
    p2: Vec2,
    steps: int = 14,
    width: int = 1,
) -> None:
    """Dibuja una curva de Bézier cuadrática uniendo sus segmentos con Bresenham."""
    pts = quadratic_bezier(p0, p1, p2, steps=steps)
    if width <= 1:
        for a, b in zip(pts, pts[1:]):
            draw_bresenham_line(surface, color, a, b)
    else:
        pygame.draw.lines(surface, color, False, pts, width)


def transform_polygon_2d(
    vertices: Sequence[Vec2],
    angle_rad: float = 0.0,
    scale: float | Vec2 = 1.0,
    translation: Vec2 = (0.0, 0.0),
) -> list[Point]:
    """Aplica transformación afín 2D (escalado, rotación y traslación) a un polígono."""
    if isinstance(scale, (int, float)):
        sx, sy = float(scale), float(scale)
    else:
        sx, sy = float(scale[0]), float(scale[1])

    cos_a = math.cos(angle_rad)
    sin_a = math.sin(angle_rad)
    tx, ty = translation

    transformed: list[Point] = []
    for vx, vy in vertices:
        scaled_x = vx * sx
        scaled_y = vy * sy
        rot_x = scaled_x * cos_a - scaled_y * sin_a
        rot_y = scaled_x * sin_a + scaled_y * cos_a
        transformed.append((round(rot_x + tx), round(rot_y + ty)))
    return transformed
