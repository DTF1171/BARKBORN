# Especificación 001 — Ventana principal y ciclo de ejecución

| Campo | Valor |
| --- | --- |
| ID | `001-game-window` |
| Estado | **Implementada (IMPLEMENTED)** — cierre documental del 2026-12-01; T-014 pendiente |
| Fecha | 2026-12-01 |
| Responsable | Equipo BARKBORN |
| Depende de | Ninguna especificación previa |
| Documentos relacionados | `docs/SDD/architecture.md`, `docs/SDD/decisions.md`, `docs/GDD.md` |

## 1. Contexto y problema

BARKBORN no disponía de un punto de entrada ejecutable ni de un ciclo de
ejecución. Sin una ventana y un bucle básicos, las funcionalidades posteriores
no disponen de un entorno donde ejecutarse y verificarse.

Esta especificación cubre únicamente el arranque mínimo de Pygame: abrir la
ventana, mantenerla activa, procesar el cierre y liberar los recursos. No
incluye ninguna mecánica de juego. Su implementación quedó registrada en
`src/main.py` el 2026-12-01.

## 2. Objetivo

Implementar la ventana principal y el ciclo de ejecución de BARKBORN mediante
un punto de entrada en `src/main.py`, usando Pygame 2.6.1 sobre Python 3.13.

## 3. Configuración

| Parámetro | Valor |
| --- | --- |
| Resolución | 800 × 450 píxeles |
| FPS objetivo | 60 |
| Título de la ventana | `BARKBORN` |
| Modo de ventana | Ventana estándar; `display.set_mode((800, 450))` sin flags adicionales |
| Contenido visual | Fondo liso, sin recursos externos |

## 4. Alcance

### 4.1 Incluido

- Punto de entrada `src/main.py`.
- Inicialización y cierre ordenado de Pygame.
- Creación de la ventana de 800 × 450 píxeles.
- Título `BARKBORN`.
- Bucle principal con procesamiento de eventos.
- Cierre mediante el evento `pygame.QUIT`.
- Control de FPS mediante `pygame.time.Clock()`.
- Limpieza de recursos con `pygame.quit()`.
- Fondo liso y actualización de pantalla, sin imágenes, sonidos ni fuentes.

### 4.2 Excluido

- Personajes, sprites o animaciones.
- Movimiento, entrada de teclado para gameplay o colisiones.
- Física y Pymunk.
- Combate, enemigos, armas o proyectiles.
- Escenas, menús, HUD o transiciones.
- Audio, fuentes, imágenes y cualquier recurso externo.
- Guardado, carga, redes o escritura de archivos.
- Redimensionado, pantalla completa o múltiples modos de ventana.
- Empaquetado o distribución del ejecutable.

## 5. Requisitos funcionales

| ID | Requisito | Verificación |
| --- | --- | --- |
| RF-001 | El proyecto debe tener un punto de entrada en `src/main.py`, ejecutable con `python src/main.py` desde la raíz. | Ejecución manual y revisión del archivo. |
| RF-002 | Pygame debe inicializarse antes de crear la ventana. | Revisión del orden de llamadas y ejecución. |
| RF-003 | La ventana debe crearse con resolución 800 × 450 y título `BARKBORN`. | Observación visual y revisión del código. |
| RF-004 | Debe existir un bucle principal que se ejecute mientras la ventana esté activa. | Revisión y ejecución sostenida. |
| RF-005 | El evento `pygame.QUIT` debe detener el bucle y finalizar el programa. | Cierre manual desde la ventana. |
| RF-006 | El bucle debe limitarse a 60 FPS usando `pygame.time.Clock().tick(60)` una vez por iteración. | Revisión del código y, opcionalmente, medición temporal. |
| RF-007 | Los recursos de Pygame deben liberarse con `pygame.quit()` en toda salida, incluida una salida por error. | Revisión de `try/finally` y prueba de cierre. |
| RF-008 | La ventana debe mostrar un fondo liso y actualizarse una vez por iteración, sin cargar recursos externos. | Observación visual y revisión de imports. |

## 6. Requisitos no funcionales

| ID | Requisito |
| --- | --- |
| RNF-001 | Usar Python 3.13.17 y Pygame 2.6.1, versiones fijadas en `requirements.txt`. |
| RNF-002 | Mantener el código legible, con constantes nombradas, funciones pequeñas y anotaciones de tipo en las funciones principales. |
| RNF-003 | No usar esperas activas ni `pygame.time.delay()`; el control de ritmo corresponde a `Clock.tick()`. |
| RNF-004 | No realizar operaciones de red, escritura de archivos ni carga de recursos. |
| RNF-005 | No importar Pymunk ni módulos de `entities/`, `scenes/`, `systems/` o `ui/`. |
| RNF-006 | Respetar la arquitectura: el único archivo de código nuevo será `src/main.py`. |
| RNF-007 | Un cierre normal debe terminar sin traza de error y con código de salida 0. |

## 7. Criterios de aceptación

| ID | Criterio |
| --- | --- |
| AC-001 | Al ejecutar `python src/main.py` desde la raíz, aparece una ventana de 800 × 450 píxeles con el título `BARKBORN`. |
| AC-002 | La ventana permanece activa y responde hasta que se cierra desde el botón de cierre. |
| AC-003 | Al cerrar la ventana, el proceso termina sin traza de error y con código de salida 0. |
| AC-004 | El código crea un `pygame.time.Clock()` y llama a `tick(60)` exactamente una vez por iteración del bucle. |
| AC-005 | No se cargan imágenes, sonidos, fuentes ni otros recursos externos; el fondo es liso. |
| AC-006 | El código no importa `pymunk` ni módulos de gameplay, y no implementa personajes, movimiento, física ni combate. |
| AC-007 | Si la ventana no puede inicializarse, el programa muestra un mensaje claro, libera Pygame y termina con código distinto de 0. |
| AC-008 | `python -m py_compile src/main.py` finaliza sin errores. |

## 8. Casos límite y errores esperados

- **Cierre en el primer fotograma:** el evento `QUIT` debe procesarse antes de
  entrar en un ciclo prolongado y el programa debe terminar correctamente.
- **Fallo al crear la ventana:** si `pygame.display.set_mode()` falla, se debe
  informar del error, ejecutar la limpieza y devolver un código distinto de 0.
- **Interrupción con Ctrl+C:** el bloque `finally` debe ejecutar
  `pygame.quit()`; la interrupción puede propagarse.
- **Equipo más lento que 60 FPS:** 60 es la tasa objetivo y el límite superior
  de `Clock.tick()`; no se garantiza una tasa exacta en hardware limitado.
- **Sin dispositivo de audio:** no se usa audio; una advertencia de
  inicialización no debe impedir que la ventana funcione.
- **Apertura y cierre repetidos:** cada ejecución debe liberar sus recursos y
  no dejar una ventana huérfana.

## 9. Dependencias y supuestos

- Python 3.13.17 y Pygame 2.6.1, según `requirements.txt` y ADR-008/009.
- No se utiliza Pymunk en esta especificación.
- `src/main.py` se ejecuta como script directo; no se requiere crear
  `src/__init__.py` en esta etapa.
- No se crea un marco de pruebas automatizado porque aún no está decidido
  (ver `docs/SDD/architecture.md`, decisiones pendientes). La verificación fue
  estática y manual.
- No se modifica `docs/GDD.md`. La actualización de estado de `docs/SDD/*` se
  realizó en el cierre documental con autorización expresa (2026-12-01).

## 10. Preguntas abiertas

Ninguna bloqueante. Supuestos de implementación:

- La ventana es estándar, no redimensionable y no usa pantalla completa.
- No se implementa la tecla Escape ni ningún otro atajo de salida.
- El fondo es de un solo color, sin texto ni elementos gráficos.

## 11. Aprobación y cierre

La especificación fue revisada y aprobada conceptualmente el **2026-12-01**.
La implementación en `src/main.py` fue revisada y aprobada el **2026-12-01**.
Estado final: **Implementada (IMPLEMENTED)**; queda pendiente únicamente la
prueba real de fallo de display (T-014).

### 11.1 Evidencia de verificación

- **Prueba manual del usuario (2026-12-01):** la ventana abrió correctamente,
  mostró el título `BARKBORN` y se cerró mediante el botón X sin errores
  aparentes. No se midió visualmente el tamaño exacto ni se registró el código
  de salida real del proceso.
- **Compilación:** `python -m py_compile src/main.py` finalizó con código 0.
  También se validó `compile(..., "exec")` en memoria.
- **Verificación estática:** constantes, imports, funciones, un único `Clock`,
  una única llamada a `tick(FPS)`, `pygame.quit()` en `finally` y ausencia de
  Pymunk, recursos externos y módulos de gameplay.
- **Pruebas de flujo con Pygame simulado:** apertura con `800 × 450`, título
  `BARKBORN`, fondo negro, `flip()`, `tick(60)`, salida 0, ruta de error con
  salida 1 y limpieza con `KeyboardInterrupt`.
- **Entorno de las verificaciones automáticas:** Python 3.15.2 sin Pygame
  instalado. No se instalaron dependencias.

### 11.2 Verificaciones pendientes

- **T-014:** no se ejecutó una prueba real de fallo de display (por ejemplo,
  con un `SDL_VIDEODRIVER` inválido) ni se comprobó un código de salida
  distinto de 0 en ese escenario. La ruta se validó únicamente con
  `pygame.error` simulado.
- No hay evidencia de las versiones exactas de Python y Pygame usadas en la
  prueba manual. La configuración objetivo sigue siendo Python 3.13.17 y
  Pygame 2.6.1 según `requirements.txt`, pero no se afirma que esas versiones
  se hayan verificado en ejecución.
