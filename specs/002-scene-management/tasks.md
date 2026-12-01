# Tareas — 002-scene-management

| Campo | Valor |
| --- | --- |
| Especificación | `002-scene-management` |
| Estado | **Borrador (DRAFT)** — implementado; aprobación formal pendiente |
| Progreso | 25 / 28 |
| Implementación | Realizada con Python 3.13.17 y Pygame 2.6.1 |

## Fase 0 — Revisión y aprobación

- [x] **T-001** Revisar `spec.md`, `plan.md` y `tasks.md` contra `docs/GDD.md`,
  `docs/SDD/architecture.md`, `docs/SDD/decisions.md` y la Spec 001; confirmar
  que el alcance no contradice la arquitectura ni el arranque existente.
- [ ] **T-002** Aprobar la especificación y cambiar su estado a **Aprobada
  (APPROVED)** antes de cerrar la implementación. Esta tarea requiere decisión
  expresa del responsable, incluidas D-001 a D-006.

## Fase 1 — Núcleo de escenas e interfaz

- [x] **T-003** Crear `src/scenes/scene.py` con `SceneName`, `SceneAction`,
  `SceneCommand` y la clase base `Scene` con `on_enter()`, `on_exit()`,
  `handle_event()`, `update()` y `draw()`.
- [x] **T-004** Crear `src/scenes/scene_manager.py` con registro de escenas,
  escena activa, delegación de eventos, cambio de escena y transición de fundido
  basada en acumuladores por fase, capaz de consumir el sobrante de un `dt`
  grande y reutilizando la superficie de transición.
- [x] **T-005** Crear `src/ui/theme.py` y `src/ui/text.py` con colores
  compartidos y utilidades de texto centrado y texto con sombra basadas en la
  fuente por defecto de Pygame.
- [x] **T-006** Crear `src/ui/menu.py` con navegación circular, activación por
  teclado, dibujo de la opción seleccionada y soporte para dibujarse sobre un
  panel semitransparente.
- [x] **T-007** Crear `src/scenes/__init__.py` y `src/ui/__init__.py` como
  paquetes, sin lógica de negocio ni efectos secundarios.

## Fase 2 — Portada y animación del mar

- [x] **T-008** Crear `src/ui/title_background.py` con carga de
  `assets/images/tittle_screen.png`, alternativas `title_screen.png`/JPEG,
  captura de errores de recursos, escalado proporcional a 800 × 450, centrado y
  bandas negras si sobran.
- [x] **T-009** Integrar la portada como fondo del menú y dibujar el menú sobre
  un panel semitransparente a la izquierda, con sombra de texto para garantizar
  el contraste de las cuatro opciones.
- [x] **T-010** Implementar la capa procedural de olas y espuma en
  `title_background.py`: superficie `SRCALPHA` reutilizada, animación actualizada
  con `dt`, máscara de agua derivada de la portada y recorte estricto a la región
  del mar.
- [x] **T-011** Definir como constantes la región del mar, la velocidad, la
  amplitud y la opacidad de la animación, y documentar que los límites iniciales
  son conservadores y deben ajustarse tras la prueba visual.
- [x] **T-027** Crear la pantalla de título con la portada a pantalla completa,
  las olas animadas y el paso al menú con cualquier tecla.
- [x] **T-028** Generar una versión desenfocada de la portada para el fondo del
  menú, con velo oscuro e intensidad de olas reducida, sin tapar la ilustración
  con barras opacas.

## Fase 3 — Escenas concretas

- [x] **T-012** Crear `MainMenuScene` con el título `BARKBORN`, las opciones
  `JUGAR`, `AYUDA`, `CRÉDITOS` y `SALIR`, el mapeo a comandos y el aviso de
  recurso ausente cuando la portada no esté disponible.
- [x] **T-013** Crear `HelpScene` con texto provisional y retorno al menú
  mediante Escape, Enter o Espacio.
- [x] **T-014** Crear `CreditsScene` con texto provisional y retorno al menú
  mediante Escape, Enter o Espacio.
- [x] **T-015** Crear `GameScene` como placeholder, con aviso de que no hay
  gameplay y retorno al menú mediante Escape.

## Fase 4 — Integración con el punto de entrada

- [x] **T-016** Modificar `src/main.py` para construir el registro de escenas,
  delegar eventos en `SceneManager`, actualizar y dibujar la escena activa,
  conservar un solo `Clock`, `tick(FPS)`, `pygame.QUIT`, `finally` y el código
  de salida. Generalizar el mensaje de error de Pygame.
- [x] **T-017** Revisar que la integración conserva los criterios de la Spec 001:
  ventana de 800 × 450, título `BARKBORN`, fondo negro, 60 FPS, cierre global y
  limpieza, con la portada como única excepción de recursos.

## Fase 5 — Verificación

- [x] **T-018** Ejecutar `python -m py_compile` sobre todos los módulos nuevos y
  `src/main.py`, y comprobar que finaliza sin errores.
- [x] **T-019** Revisar imports y alcance: sin Pymunk, sin dependencias nuevas,
  sin personajes, movimiento, física ni combate; única lectura de `assets/` para
  la portada; sin ciclos de importación; sin superficies nuevas por fotograma.
- [x] **T-020** Ejecutar pruebas de lógica con un doble de Pygame para
  navegación, activación, comandos, cambio de escena, entradas ignoradas durante
  la transición y transición con `dt` grande que consuma el sobrante.
- [x] **T-021** Ejecutar la prueba visual de la portada: fondo visible, escalado
  proporcional sin deformación, bandas negras correctas y legibilidad de las
  cuatro opciones sobre el panel.
- [x] **T-022** Ejecutar la prueba visual de la animación: el agua se mueve solo
  en la región del mar, en bucle y sin cubrir personajes, logo ni texto; la
  portada completa no vibra ni se deforma.
- [x] **T-023** Verificar el comportamiento con la portada ausente o corrupta
  mediante una prueba automática con rutas inexistentes o un doble que lance
  `pygame.error`; el menú debe seguir utilizable con fondo sólido y aviso.
- [ ] **T-024** Ejecutar la aplicación en una ventana real y recorrer manualmente
  el menú, `AYUDA`, `CRÉDITOS`, `JUGAR`, los retornos, `SALIR` y el cierre con X.
  La lógica ya se verificó de forma headless, pero falta la prueba humana.
- [x] **T-025** Registrar los resultados reales en `spec.md` y dejar constancia
  del estado; el paso a **Implementada** formal queda pendiente de T-002.

## Fase 6 — Cierre documental

- [ ] **T-026** Con autorización expresa, actualizar `README.md`,
  `docs/SDD/architecture.md` y `docs/SDD/decisions.md` para reflejar el sistema
  de escenas, la portada, la animación del mar y las decisiones aprobadas.

## Trazabilidad requisito → tarea → criterio

| Requisito | Tareas | Criterio de aceptación |
| --- | --- | --- |
| RF-001 | T-003, T-012, T-013, T-014, T-015 | AC-001, AC-013 |
| RF-002 | T-004, T-007 | AC-001, AC-013 |
| RF-003 | T-027, T-028 | AC-001 |
| RF-004 | T-006, T-012 | AC-001 |
| RF-005 | T-006, T-012 | AC-002 |
| RF-006 | T-006, T-020 | AC-002 |
| RF-007 | T-006, T-012, T-020 | AC-003 |
| RF-008 | T-012, T-015, T-016 | AC-004 |
| RF-009 | T-013 | AC-005 |
| RF-010 | T-014 | AC-006 |
| RF-011 | T-012, T-016 | AC-007 |
| RF-012 | T-015 | AC-004 |
| RF-013 | T-015 | AC-004 |
| RF-014 | T-013, T-014 | AC-005, AC-006 |
| RF-015 | T-004, T-020 | AC-008 |
| RF-016 | T-016 | AC-010 |
| RF-017 | T-004, T-016, T-024 | AC-009 |
| RF-018 | T-016, T-024 | AC-007 |
| RF-019 | T-005, T-019 | AC-011 |
| RF-020 | T-019 | AC-011 |
| RF-021 | T-008, T-023 | AC-016, AC-021 |
| RF-022 | T-008, T-009, T-021 | AC-017 |
| RF-023 | T-027, T-028 | AC-016 |
| RF-024 | T-009, T-021 | AC-018 |
| RF-025 | T-010, T-022 | AC-019 |
| RF-026 | T-010, T-020 | AC-020 |
| RF-027 | T-010, T-011, T-022 | AC-019, AC-022 |
| RF-028 | T-008, T-010, T-019 | AC-019, AC-022 |
| RF-029 | T-008, T-023 | AC-021 |
| RF-030 | T-027 | AC-023 |
| RNF-006 | T-016, T-017 | AC-010, AC-014 |
| RNF-007 | T-016, T-017 | AC-014 |
| RNF-010 | T-004, T-007 | AC-013 |
| RNF-012 | T-018, T-019, T-020, T-021, T-022, T-023, T-024 | AC-012, AC-015 |
| RNF-014 | T-008, T-019 | AC-016 |
| RNF-015 | T-010, T-020 | AC-020 |
| RNF-016 | T-009, T-010, T-022 | AC-018, AC-019, AC-022 |

## Definición de terminado

La especificación solo podrá marcarse como **Implementada** formalmente cuando:

- D-001 a D-006 hayan sido aprobadas (T-002).
- Todos los criterios de aceptación aplicables estén verificados.
- La compilación y las pruebas de lógica hayan finalizado sin errores.
- La portada se cargue una sola vez, se escale sin deformación y tenga fallback
  funcional ante recurso ausente o inválido.
- La animación del mar esté limitada por la máscara de agua, use `dt` y no tape
  personajes, logo ni menú.
- La prueba manual en ventana real se haya ejecutado (T-024).
- `src/main.py` conserve el cierre ordenado y la limpieza de Pygame.
- No se hayan añadido dependencias, recursos externos distintos de la portada ni
  gameplay fuera del alcance.

## Registro de bloqueos y decisiones pendientes

- **Aprobación:** D-001 a D-006 siguen pendientes; ver `spec.md`, sección 10.
  D-007 quedó resuelta al incorporarse `tittle_screen.png`.
- **Nombre del recurso:** el archivo real es `assets/images/tittle_screen.png`
  (con dos `t`). El código admite también `title_screen.png` y los JPEG, sin
  renombrar el original.
- **Entorno:** el intérprete por defecto es Python 3.15.2 y no tiene Pygame; la
  implementación se verificó con Python 3.13.17 y Pygame 2.6.1, que es el
  entorno objetivo de `requirements.txt`.
- **Prueba manual:** la lógica y el render se verificaron de forma headless; la
  interacción en una ventana real queda pendiente (T-024).
- **Cierre documental:** T-026 requiere autorización expresa.
