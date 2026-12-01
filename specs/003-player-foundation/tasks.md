# Tareas — 003-player-foundation

| Campo | Valor |
| --- | --- |
| Especificación | `003-player-foundation` |
| Estado | **Implementada (IMPLEMENTED)** |
| Progreso | 14 / 14 |
| Verificación | `py -3.13 -m unittest discover -s tests -v` (10 tests OK) |

## Fase 1 — Sistemas base

- [x] **T-001** Crear `src/systems/physics.py` con gravedad, velocidad terminal, interpolación `move_toward`, resolución de colisiones AABB por ejes y límite horizontal del escenario.
- [x] **T-002** Crear `src/systems/camera.py` con seguimiento horizontal suavizado y recorte a los bordes del nivel.
- [x] **T-003** Crear `src/systems/input_state.py` con la estructura `InputState` para desacoplar la simulación del teclado físico.

## Fase 2 — Entidades jugables

- [x] **T-004** Implementar a Dahiana en `src/entities/player.py`: movimiento horizontal fluido, salto único desde el suelo, cadencia de disparo, salud, invulnerabilidad, escudo y dibujo provisional.
- [x] **T-005** Implementar los proyectiles en `src/entities/projectile.py` con velocidad horizontal, tiempo de vida y colisión contra plataformas y bordes.
- [x] **T-006** Implementar el enemigo básico en `src/entities/enemy.py` con patrulla, detección de bordes de plataforma, puntos de vida, estado distraído y daño por contacto.
- [x] **T-007** Implementar a Apolo y Luna en `src/entities/companion.py` con perfiles, seguimiento automático, salto de acompañamiento, habilidad especial, enfriamiento configurable de 12 s e icono reutilizable.

## Fase 3 — Escenario, simulación e interfaz

- [x] **T-008** Crear `src/world/level.py` con el escenario de prueba de 2600 × 450 px, fondo costero pre-renderizado, plataformas alcanzables y puntos de aparición.
- [x] **T-009** Crear `src/world/game_world.py` con la máquina de estados (`SELECT`, `PLAYING`, `DEAD`, `CLEARED`), actualización con subpasos, aplicación de habilidades, colisiones y control de caídas al vacío.
- [x] **T-010** Crear `src/ui/hud.py` con corazones de vida, contador de enemigos, panel del compañero con barra de enfriamiento y pantallas de selección, derrota y zona despejada.
- [x] **T-011** Integrar `src/scenes/game_scene.py` con `GameWorld` y `HUD`, manteniendo el contrato con `SceneManager` y el retorno al menú con `ESC`.

## Fase 4 — Documentación SDD y verificación

- [x] **T-012** Redactar `specs/003-player-foundation/spec.md` y `specs/003-player-foundation/tasks.md` sin modificar el estado de borrador de la Spec 002.
- [x] **T-013** Crear y ejecutar `tests/test_gameplay.py` cubriendo las 10 pruebas obligatorias en modo headless (`SDL_VIDEODRIVER=dummy`).
- [x] **T-014** Comprobar compilación limpia de todo el proyecto y dejar los cambios listos para commit y push en `main`.
