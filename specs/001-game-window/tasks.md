# Tareas — 001-game-window

| Campo | Valor |
| --- | --- |
| Especificación | `001-game-window` |
| Estado | **Implementada** (T-014 pendiente: prueba real de fallo de display) |
| Progreso | 15 / 16 |
| Implementación | Completada y verificada; queda una prueba de error no ejecutada |

## Fase 0 — Revisión y aprobación

- [x] **T-001** Revisar `spec.md`, `plan.md` y `tasks.md`; confirmar que el
  alcance coincide con la configuración solicitada.
- [x] **T-002** Marcar la especificación como **Aprobada** antes de escribir
  código. (Completada el 2026-12-01.)

> Aprobación completada. La implementación puede comenzar por la Fase 1.

## Fase 1 — Implementación

- [x] **T-003** Crear `src/main.py` con docstring de módulo, imports de
  `sys` y `pygame`, y las constantes `WINDOW_WIDTH`, `WINDOW_HEIGHT`,
  `WINDOW_SIZE`, `WINDOW_TITLE`, `FPS` y `BACKGROUND_COLOR`.
- [x] **T-004** Implementar `create_window()` para llamar a
  `pygame.display.set_mode(WINDOW_SIZE)` y
  `pygame.display.set_caption(WINDOW_TITLE)`.
- [x] **T-005** Implementar `process_events()` para recorrer
  `pygame.event.get()` y devolver `False` al recibir `pygame.QUIT`.
- [x] **T-006** Implementar `run_game(screen)` con `pygame.time.Clock()`,
  el bucle, `screen.fill()`, `pygame.display.flip()` y `clock.tick(FPS)`.
- [x] **T-007** Implementar `main()` con `pygame.init()`, creación de ventana,
  ejecución, captura de `pygame.error`, mensaje en `sys.stderr`,
  `pygame.quit()` en `finally` y códigos de salida 0/1.
- [x] **T-008** Añadir el bloque `if __name__ == "__main__":` con
  `raise SystemExit(main())`.

## Fase 2 — Verificación

- [x] **T-009** Ejecutar `python -m py_compile src/main.py` y comprobar que
  finaliza sin errores. (Completada: compilación exitosa con Python 3.15.2.)
- [x] **T-010** Ejecutar `python src/main.py` y comprobar que la ventana mide
  800 × 450 píxeles, se titula `BARKBORN` y permanece activa.
  (Completada con la confirmación manual del usuario: la ventana abrió y mostró
  el título `BARKBORN`. El tamaño visual exacto no se midió de forma
  independiente; el código pasa `(800, 450)` a `set_mode()`.)
- [x] **T-011** Cerrar la ventana con el botón de cierre y comprobar que el
  proceso termina sin traza de error y con código 0.
  (Completada con la confirmación manual del usuario: cierre mediante el botón
  X sin errores aparentes. El valor real de `$LASTEXITCODE` no se registró; el
  flujo automatizado con Pygame simulado devuelve 0.)
- [x] **T-012** Revisar que existe un solo `Clock`, que `tick(60)` se llama una
  vez por iteración y que no hay esperas activas. (Revisión estática
  completada.)
- [x] **T-013** Verificar que no se importa `pymunk`, que no se cargan recursos
  de `assets/` y que no hay personajes, movimiento, física ni combate.
  (Revisión estática completada.)
- [ ] **T-014** Probar la ruta de error de display si el entorno lo permite y
  comprobar el código de salida distinto de 0.
  **Pendiente:** no se ejecutó una prueba real con un fallo de display. La ruta
  se validó únicamente con un `pygame.error` simulado; no se comprobó el código
  de salida real en ese escenario.

## Fase 3 — Cierre documental

- [x] **T-015** Registrar los resultados de verificación en `spec.md` y cambiar
  su estado a **Implementada** cuando corresponda.
  (Completada el 2026-12-01: resultados registrados en `spec.md`; estado
  actualizado a **Implementada**.)
- [x] **T-016** Evaluar, con autorización expresa, la actualización de
  `README.md`, `docs/SDD/architecture.md` y `docs/SDD/decisions.md` para
  reflejar el punto de entrada y la resolución. No se modifican sin
  autorización.
  (Completada el 2026-12-01 con autorización del usuario: documentación general
  actualizada. También se sincronizó `docs/SDD/requirements.md`.)

## Trazabilidad requisito → tarea → criterio

| Requisito | Tareas | Criterio de aceptación |
| --- | --- | --- |
| RF-001 | T-003, T-008 | AC-001 |
| RF-002 | T-007 | AC-001, AC-007 |
| RF-003 | T-004 | AC-001 |
| RF-004 | T-006 | AC-002 |
| RF-005 | T-005 | AC-002 |
| RF-006 | T-006 | AC-004 |
| RF-007 | T-007 | AC-003, AC-007 |
| RF-008 | T-006 | AC-005 |
| RNF-001 | T-003, T-010 | AC-001 |
| RNF-005 | T-013 | AC-006 |
| RNF-007 | T-007, T-011 | AC-003 |

## Registro de verificaciones pendientes

- **T-014:** falta ejecutar una prueba real de fallo de display (por ejemplo,
  con un `SDL_VIDEODRIVER` inválido) y comprobar un código de salida distinto
  de 0. La lógica se validó solo con un `pygame.error` simulado.
- **Versiones exactas:** no hay evidencia de las versiones de Python y Pygame
  usadas en la prueba manual del usuario. La configuración objetivo sigue siendo
  Python 3.13.17 y Pygame 2.6.1, pero no se afirma que esas versiones exactas se
  hayan verificado en ejecución.

Las verificaciones automáticas disponibles se ejecutaron en un entorno con
Python 3.15.2 sin Pygame instalado; no se instalaron dependencias.
