# Especificación 003 — Protagonista, compañeros y primer prototipo jugable

| Campo | Valor |
| --- | --- |
| ID | `003-player-foundation` |
| Título | Protagonista (Dahiana), compañeros (Apolo y Luna) y escenario de prueba jugable |
| Estado | **Implementada (IMPLEMENTED)** — verificada con suite automatizada headless |
| Fecha | 2026-12-01 |
| Depende de | `001-game-window`, `002-scene-management` (sigue en Borrador; pendiente de validación visual en ventana real) |

## 1. Contexto y objetivo

Con la ventana de Pygame (`001`) y el sistema de escenas y portada (`002`) ya operativos, BARKBORN necesita su primera versión jugable de acción 2D tipo *run and gun* con desplazamiento lateral. Esta especificación define el núcleo jugable protagonizado por **Dahiana Ramírez** junto a su compañero canino elegible (**Apolo** o **Luna**) en un escenario de prueba completo.

## 2. Alcance

Incluye:

- **Dahiana Ramírez** como protagonista controlable: movimiento horizontal con aceleración y fricción, salto desde el suelo con gravedad, disparo con cadencia, puntos de vida, invulnerabilidad temporal tras daño y retroceso.
- **Compañeros de apoyo no controlables**:
  - **Apolo** (husky beige y blanco): habilidad **Rastreo**, que distrae y detiene a los enemigos durante 4 s.
  - **Luna** (labrador negro con mancha blanca en el pecho): habilidad **Bloqueo**, que otorga un escudo de 6 s capaz de absorber el próximo impacto sin perder salud.
- Selección de compañero al iniciar `GameScene` (con `A/D`, flechas, `1`/`2` y `ENTER`/`ESPACIO`).
- Enfriamiento (*cooldown*) configurable de habilidades, fijado inicialmente en **12 s**.
- Seguimiento automático del compañero con salto autónomo para acompañar a Dahiana por plataformas.
- **Proyectiles** horizontales con tiempo de vida y colisión contra plataformas y enemigos.
- **Enemigo básico** con patrulla sobre plataformas/suelo, detección de bordes y muros, 2 puntos de vida y daño por contacto.
- **Escenario de prueba** de 2600 × 450 px con tramos de suelo, brechas salvables, plataformas elevadas encadenadas y fondo costero pre-renderizado.
- **Cámara 2D** con seguimiento horizontal suavizado y anclaje a los límites del escenario.
- **HUD** en pantalla: corazones de salud, contador de enemigos restantes, panel del compañero con barra y estado de enfriamiento, recordatorio de controles y pantallas de selección, derrota (`DERROTADA`) y victoria (`ZONA DESPEJADA`) con reinicio (`R`) y salida al menú (`ESC`).

Queda fuera de alcance:

- Los cuatro biomas definitivos de Colombia.
- Spritesheets definitivos, música o efectos de sonido.
- Uso de Pymunk o nuevas dependencias externas.
- Modificaciones en la pantalla de título, créditos o animaciones de la portada (la Spec 002 permanece en estado **Borrador**).

## 3. Controles

| Entrada | Acción |
| --- | --- |
| `A` / `D` o `←` / `→` | Movimiento horizontal de Dahiana (y cambio de tarjeta en la selección de compañero) |
| `ESPACIO` | Saltar (solo cuando Dahiana toca el suelo) / confirmar compañero |
| `J` | Disparar proyectiles en la dirección en la que mira Dahiana |
| `E` | Activar la habilidad especial del compañero (si el enfriamiento está listo) |
| `1` / `2` | Selección directa de Apolo o Luna en la pantalla inicial de la partida |
| `R` | Reiniciar la partida tras derrota o tras despejar la zona |
| `ESC` | Regresar al menú principal en cualquier momento |

## 4. Requisitos funcionales

| ID | Requisito | Verificación |
| --- | --- | --- |
| RF-001 | Al entrar en `GameScene` desde el menú principal, debe mostrarse el selector de compañero entre Apolo y Luna antes de iniciar la acción. | `test_01_startup_and_transition_to_game_scene` |
| RF-002 | Dahiana debe desplazarse a izquierda y derecha con aceleración y fricción suaves, actualizando su dirección de mirada y disparo. | `test_02_horizontal_movement_left_and_right` |
| RF-003 | Dahiana debe estar sometida a gravedad constante y solo poder saltar cuando está apoyada sobre una superficie sólida (`on_ground = True`), impidiendo el salto infinito en el aire. | `test_03_jump_gravity_and_no_infinite_jump` |
| RF-004 | Las colisiones AABB con plataformas y suelo deben resolverse por ejes (horizontal y vertical), permitiendo aterrizar sobre plataformas elevadas y bloqueando el paso lateral. | `test_04_platform_collisions_vertical_and_horizontal` |
| RF-005 | Pulsar `J` debe disparar proyectiles con cadencia controlada que desaparecen al chocar con plataformas, salir del nivel o impactar enemigos. | `test_05_shooting_and_enemy_elimination` |
| RF-006 | Los enemigos básicos deben patrullar sin caer por los bordes de su plataforma, recibir daño de proyectiles, quedar eliminados al agotar su vida y causar daño por contacto a Dahiana. | `test_05_shooting_and_enemy_elimination`, `test_07_companion_abilities_apolo_and_luna` |
| RF-007 | Tanto Apolo como Luna deben seguir automáticamente a Dahiana y saltar cuando ella asciende a una plataforma cercana, sin ser personajes de combate controlables. | `test_06_companion_follow_apolo_and_luna` |
| RF-008 | Al pulsar `E`, Apolo debe distraer y detener a los enemigos durante 4 s, y Luna debe otorgar a Dahiana un escudo de 6 s que bloquee el próximo impacto sin pérdida de vida. | `test_07_companion_abilities_apolo_and_luna` |
| RF-009 | La habilidad del compañero debe entrar en un enfriamiento configurable de 12 s tras activarse, impidiendo nuevas activaciones hasta que el contador llegue a cero. | `test_08_ability_cooldown_of_twelve_seconds` |
| RF-010 | La cámara debe seguir horizontalmente a Dahiana y mantenerse dentro de los límites `[0, ancho_nivel - ancho_ventana]`. | Inspección y prueba de recorrido |
| RF-011 | Pulsar `ESC` en `GameScene` debe regresar al menú principal mediante la transición del `SceneManager`, y el evento `pygame.QUIT` debe cerrar el juego limpiamente. | `test_09_escape_returns_to_main_menu`, `test_10_clean_shutdown` |

## 5. Criterios de aceptación

- **AC-001**: Desde el arranque (`TITLE` → `MAIN_MENU` → `JUGAR`), se entra en `GameScene`, se elige a Apolo o Luna y comienza la partida sin errores.
- **AC-002**: Dahiana se mueve a ambos lados, salta una sola vez desde el suelo, cae por gravedad y aterriza sobre el suelo y sobre plataformas elevadas.
- **AC-003**: Los disparos impactan y eliminan enemigos; al eliminar a todos los enemigos del escenario, el estado pasa a `CLEARED` (`ZONA DESPEJADA`).
- **AC-004**: Apolo y Luna siguen a Dahiana sin requerir control directo del jugador.
- **AC-005**: La habilidad de Apolo detiene a los enemigos y la de Luna absorbe un golpe sin reducir la salud de Dahiana; ambas respetan el enfriamiento de 12 s.
- **AC-006**: `ESC` devuelve al menú principal y el cierre de ventana finaliza la aplicación con código 0.

## 6. Decisiones técnicas y arquitectura

| Decisión | Elección | Justificación |
| --- | --- | --- |
| Separación modular | `src/systems/` (`physics.py`, `camera.py`, `input_state.py`), `src/entities/` (`player.py`, `companion.py`, `enemy.py`, `projectile.py`), `src/world/` (`level.py`, `game_world.py`), `src/ui/hud.py` y `src/scenes/game_scene.py` | Evita concentrar la lógica en `game_scene.py` y permite probar `GameWorld` de forma determinista sin teclado real. |
| Física propia sin Pymunk | Integración con subpasos máximos de `1/60 s` y resolución AABB separada por ejes en `src/systems/physics.py` | Suficiente y predecible para un plataformas *run and gun*, sin dependencias extra ni sobrecarga. |
| Gráficos provisionales | Dibujo vectorial con primitivas de Pygame encapsulado en `draw()` de cada entidad y en `draw_companion_icon()` | Permite jugar y distinguir siluetas desde hoy dejando un único punto de sustitución cuando lleguen los spritesheets. |
| Fondo y HUD | Fondo de 2600 × 450 px y paneles semitransparentes pre-renderizados una sola vez al construir el nivel y el HUD; caché de textos de enfriamiento y contador de enemigos | Evita crear superficies innecesarias en cada fotograma y mantiene 60 FPS estables. |
| Selección de compañero | Superposición inicial dentro de `GameScene` (`WorldState.SELECT`) | No altera el menú principal ni la Spec 002 y permite cambiar de compañero en cada entrada a `JUGAR`. |

## 7. Verificación ejecutada

- Compilación de todos los módulos de `src/` con `py -3.13 -m py_compile`: sin errores.
- Suite `py -3.13 -m unittest discover -s tests -v` (`tests/test_gameplay.py`): **10 / 10 pruebas superadas** con `SDL_VIDEODRIVER=dummy`.
- Inspección visual mediante capturas generadas de la selección de compañero, partida en curso con proyectiles y activación de habilidad.
