# Especificación 002 — Gestión básica de escenas y menú principal

| Campo | Valor |
| --- | --- |
| ID | `002-scene-management` |
| Estado | **Borrador (DRAFT)** — implementado a petición del responsable; aprobación formal de D-001 a D-006 pendiente |
| Fecha | 2026-12-01 |
| Responsable | Equipo BARKBORN |
| Depende de | `001-game-window` (implementada) |
| Documentos relacionados | `docs/GDD.md`, `docs/SDD/architecture.md`, `docs/SDD/decisions.md`, `specs/001-game-window/spec.md` |

## 1. Contexto y problema

La Spec 001 dejó implementado un arranque mínimo de Pygame en `src/main.py`:
ventana de 800 × 450, título `BARKBORN`, bucle a 60 FPS, fondo negro, cierre
mediante `pygame.QUIT` y limpieza en `finally`. Ese arranque no tiene todavía
estados de juego ni interfaz de navegación.

Para continuar sin mezclar responsabilidades, BARKBORN necesita una base mínima
de escenas y un menú principal que permita elegir entre jugar, consultar ayuda,
ver créditos o salir. Esta especificación define ese incremento y su integración
con el bucle existente, sin implementar todavía gameplay real.

## 2. Objetivo

Diseñar un sistema básico de escenas para BARKBORN, con una escena activa y
transiciones simples, e integrarlo con `src/main.py` para mostrar un menú
principal navegable por teclado con las opciones **JUGAR**, **AYUDA**,
**CRÉDITOS** y **SALIR**.

El resultado esperado es una aplicación que arranca en el menú principal, permite
navegar y activar sus opciones, muestra pantallas provisionales de ayuda,
créditos y juego, y vuelve al menú sin introducir personajes, física, combate ni
niveles jugables. La pantalla principal usará la portada disponible como fondo y
animará de forma discreta y localizada solo la región del mar.

## 3. Configuración

| Parámetro | Valor |
| --- | --- |
| Resolución | 800 × 450 píxeles |
| FPS objetivo | 60 |
| Título de la ventana | `BARKBORN` |
| Fondo de ventana | Negro liso, `(0, 0, 0)` |
| Escena inicial | Pantalla de título; cualquier tecla pasa al menú principal |
| Opciones del menú | `JUGAR`, `AYUDA`, `CRÉDITOS`, `SALIR` |
| Navegación | Teclado |
| Transición | Fundido a negro y desde negro |
| Duración de transición | 0,30 s aproximados, configurable por constante |
| Portada | `assets/images/tittle_screen.png` (nombre real del archivo); se admite `title_screen.png` y el JPEG como fallback |
| Imagen disponible | PNG, 1376 × 768 píxeles, 1 800 885 bytes |
| Ajuste de la portada | Escalado proporcional a 800 × 447; bandas negras de 1-2 px |
| Fondo del menú | Portada desenfocada con velo oscuro |
| Animación del mar | Ondas procedurales limitadas por una máscara de agua, actualizadas con `dt` |
| Recursos externos | Solo la portada; texto con la fuente por defecto de Pygame |
| Punto de entrada | `src/main.py` |

## 4. Alcance

### 4.1 Incluido

- Interfaz base de escena con procesamiento de eventos, actualización y dibujo.
- Gestor de escenas con una única escena activa y un registro de escenas.
- Cambio de escena por identificador.
- Transición visual de fundido entre escenas.
- Pantalla de título con la portada a pantalla completa y olas animadas; cualquier
  tecla inicia el paso al menú principal.
- Menú principal con título `BARKBORN` y las opciones `JUGAR`, `AYUDA`,
  `CRÉDITOS` y `SALIR`.
- Navegación vertical con teclado y selección visible.
- Activación de la opción seleccionada con Enter o Espacio.
- Escena de juego provisional, sin gameplay.
- Pantallas provisionales de ayuda y créditos.
- Retorno al menú desde las pantallas secundarias mediante Escape, Enter o
  Espacio.
- Salida del juego mediante la opción `SALIR`.
- Integración con el bucle de `src/main.py`, conservando el cierre global y la
  limpieza de Pygame.
- Carga de la portada desde `assets/images/title_screen.png`; si no existe, uso
  provisional de `assets/images/title_screen.jpeg`.
- Escalado proporcional de la portada para caber en 800 × 450 sin deformación.
- Menú principal dibujado sobre la portada con un panel semitransparente y texto
  con contraste suficiente.
- Animación procedural y localizada del mar mediante ondas, reflejos o líneas
  de espuma, actualizada con `dt`.
- Fallback a un fondo sólido si la portada no existe o no puede cargarse.
- Texto y elementos de interfaz dibujados proceduralmente; no se cargan sonidos,
  fuentes externas ni otras imágenes.

### 4.2 Excluido

- Personajes, enemigos, armas, proyectiles o animaciones de gameplay.
- Movimiento, colisiones, físicas o Pymunk.
- Niveles jugables, mapas, cámara o progresión.
- Combate, HUD de juego o sistemas de puntuación.
- Menús de pausa, opciones de configuración, guardado o carga.
- Pila de escenas, escenas superpuestas o pausa de una escena inferior.
- Ratón, mando o controles configurables.
- Audio, música, fuentes externas o imágenes adicionales distintas de la
  portada.
- Recursos de `assets/` distintos de `assets/images/title_screen.png` o, como
  fallback provisional, `assets/images/title_screen.jpeg`.
- Deformación de la portada o animación de la ilustración completa.
- Animaciones complejas distintas del fundido de transición y de la animación
  procedural localizada del mar.
- Localización, textos definitivos o créditos reales.
- Empaquetado o distribución del ejecutable.

## 5. Requisitos funcionales

| ID | Requisito | Verificación |
| --- | --- | --- |
| RF-001 | Debe existir una interfaz común de escena con métodos para procesar eventos, actualizar y dibujar. | Revisión del código y pruebas de flujo con Pygame simulado. |
| RF-002 | Debe existir un gestor que mantenga una única escena activa, registre las escenas disponibles y permita cambiar de escena por identificador. | Revisión del código y pruebas unitarias de lógica. |
| RF-003 | La aplicación debe arrancar en la pantalla de título con la portada visible. | Ejecución manual y prueba de flujo. |
| RF-004 | El menú principal debe mostrar el título `BARKBORN` y las opciones `JUGAR`, `AYUDA`, `CRÉDITOS` y `SALIR`. | Observación visual y revisión de constantes. |
| RF-005 | La opción seleccionada debe distinguirse visualmente de las demás. | Observación visual y revisión del dibujo del menú. |
| RF-006 | Las teclas Arriba y W deben mover la selección a la opción anterior; Abajo y S, a la siguiente. La navegación debe ser circular. | Pruebas de flujo con eventos de teclado simulados y prueba manual. |
| RF-007 | Enter, Espacio y Enter del teclado numérico deben activar la opción seleccionada. | Pruebas de flujo y prueba manual. |
| RF-008 | `JUGAR` debe cambiar a la escena de juego provisional. | Prueba manual y prueba de comando. |
| RF-009 | `AYUDA` debe cambiar a una pantalla de ayuda provisional. | Prueba manual y prueba de comando. |
| RF-010 | `CRÉDITOS` debe cambiar a una pantalla de créditos provisional. | Prueba manual y prueba de comando. |
| RF-011 | `SALIR` debe solicitar el cierre ordenado de la aplicación. | Prueba manual y prueba de comando. |
| RF-012 | La escena de juego provisional debe mostrar un título y un mensaje que indiquen que el gameplay no está implementado. | Observación visual y revisión del código. |
| RF-013 | En la escena de juego provisional, Escape debe volver al menú principal. | Prueba manual. |
| RF-014 | En las pantallas de ayuda y créditos, Escape, Enter o Espacio deben volver al menú principal. | Prueba manual. |
| RF-015 | Los cambios de escena deben usar una transición de fundido a negro y desde negro; las entradas deben ignorarse mientras la transición esté activa. | Observación visual y pruebas de flujo. |
| RF-016 | El bucle de `src/main.py` debe delegar los eventos en el gestor de escenas, actualizar la escena activa y dibujarla antes de `pygame.display.flip()`. | Revisión del código y ejecución manual. |
| RF-017 | El evento `pygame.QUIT` debe cerrar la aplicación desde cualquier escena, incluso durante una transición. | Prueba manual y prueba de flujo. |
| RF-018 | La opción `SALIR` y el cierre de ventana deben terminar el proceso sin traza de error y con código 0. | Prueba manual y comprobación de `$LASTEXITCODE`. |
| RF-019 | Los textos de la interfaz deben dibujarse con la fuente por defecto de Pygame; no se cargan fuentes externas. | Revisión de imports y del código de dibujo. |
| RF-020 | No debe importarse Pymunk ni implementarse personajes, movimiento, física o combate. | Revisión estática de imports y alcance. |
| RF-021 | La portada debe cargarse desde `assets/images/tittle_screen.png`; si no existe, debe intentarse `title_screen.png` y, por último, el JPEG como recurso provisional. | Revisión del código y prueba con el recurso actual. |
| RF-022 | La portada debe escalarse conservando su proporción para caber en 800 × 450, sin deformación; si sobra espacio, se admite letterbox negro. | Revisión del cálculo de escala y observación visual. |
| RF-023 | La portada debe mostrarse a pantalla completa en la pantalla de título y como fondo desenfocado del menú principal. | Observación visual y revisión del código. |
| RF-024 | Las opciones `JUGAR`, `AYUDA`, `CRÉDITOS` y `SALIR` deben mostrarse sobre la portada con contraste suficiente, usando un panel semitransparente y/o sombra de texto. | Observación visual y revisión del dibujo del menú. |
| RF-025 | El mar de la portada debe animarse con ondas, reflejos o líneas de espuma procedurales, sin animar ni deformar la ilustración completa. | Observación visual y revisión del código. |
| RF-026 | La animación del mar debe actualizarse con `dt` y mantenerse en un bucle suave y discreto, sin desplazamientos fijos por fotograma. | Revisión del código y observación visual. |
| RF-027 | La animación debe restringirse al agua mediante una máscara derivada de la propia portada, evitando personajes, logo, texto, rocas y arena; los límites podrán ajustarse tras la prueba visual. | Observación visual y revisión de la máscara. |
| RF-028 | Las superficies de portada, olas y transición deben reutilizarse; no deben crearse superficies nuevas en cada fotograma. | Revisión del código. |
| RF-029 | Si la portada no existe o no puede cargarse, el menú debe seguir siendo utilizable sobre un fondo sólido, mostrando una advertencia y sin provocar un cierre inesperado. | Prueba con recurso ausente o inválido y revisión del código. |
| RF-030 | Cualquier tecla pulsada en la pantalla de título debe iniciar el fundido hacia el menú principal. | Prueba de flujo y prueba manual. |

## 6. Requisitos no funcionales

| ID | Requisito |
| --- | --- |
| RNF-001 | Usar Python 3.13.17 y Pygame 2.6.1 como entorno objetivo, según `requirements.txt` y ADR-008/009. |
| RNF-002 | Mantener la arquitectura modular: escenas en `src/scenes/`, componentes de interfaz en `src/ui/` y punto de entrada en `src/main.py`. |
| RNF-003 | No añadir dependencias nuevas ni modificar `requirements.txt`. |
| RNF-004 | No importar Pymunk en esta especificación. |
| RNF-005 | No cargar sonidos, fuentes externas, datos de `data/` ni imágenes distintas de la portada. La portada permitida es `assets/images/tittle_screen.png` o sus alternativas `title_screen.png` y JPEG. |
| RNF-006 | Mantener una sola instancia de `pygame.time.Clock()` y llamar a `tick(FPS)` exactamente una vez por iteración del bucle principal. |
| RNF-007 | Mantener la resolución de 800 × 450, el título `BARKBORN`, el fondo negro y el cierre ordenado con `pygame.quit()` en `finally`. |
| RNF-008 | No realizar operaciones de red, escritura de archivos ni persistencia. |
| RNF-009 | Usar código legible, nombres claros, constantes para colores, tiempos y textos, y anotaciones de tipo en las interfaces principales. |
| RNF-010 | Evitar importaciones circulares: el gestor de escenas no debe depender de las escenas concretas; `src/main.py` compone el registro. |
| RNF-011 | Reutilizar la superficie de transición y evitar crear superficies nuevas en cada fotograma. |
| RNF-012 | La verificación debe incluir compilación sintáctica, revisión estática, pruebas de lógica con Pygame simulado y prueba manual. |
| RNF-013 | La nueva funcionalidad no debe romper los criterios de la Spec 001 relativos a ventana, FPS, cierre, limpieza y ausencia de recursos externos, salvo la portada autorizada por esta especificación. |
| RNF-014 | La portada debe cargarse y escalarse una sola vez al crear la escena del menú, no en cada fotograma. |
| RNF-015 | La animación del mar debe basarse en tiempo (`dt`) y en parámetros configurables de velocidad, amplitud y periodo; no en incrementos fijos por fotograma. |
| RNF-016 | La animación debe ser discreta y no alterar la legibilidad del menú ni la percepción de la ilustración original. |

## 7. Criterios de aceptación

| ID | Criterio |
| --- | --- |
| AC-001 | Al ejecutar `python src/main.py` desde la raíz, aparece la pantalla de título con la portada y, al pulsar cualquier tecla, el menú principal con el título `BARKBORN` y las opciones `JUGAR`, `AYUDA`, `CRÉDITOS` y `SALIR`. |
| AC-002 | La opción seleccionada se distingue visualmente y cambia al pulsar Arriba/Abajo o W/S, incluyendo el salto circular entre la primera y la última opción. |
| AC-003 | Enter, Espacio y Enter del teclado numérico activan la opción seleccionada. |
| AC-004 | `JUGAR` muestra la escena de juego provisional y Escape vuelve al menú principal. |
| AC-005 | `AYUDA` muestra la pantalla de ayuda provisional y Escape, Enter o Espacio vuelven al menú principal. |
| AC-006 | `CRÉDITOS` muestra la pantalla de créditos provisional y Escape, Enter o Espacio vuelven al menú principal. |
| AC-007 | `SALIR` cierra la aplicación sin traza de error y con código de salida 0. |
| AC-008 | Los cambios de escena usan un fundido a negro y desde negro de aproximadamente 0,30 s; las entradas se ignoran mientras dura la transición. |
| AC-009 | Cerrar la ventana con el botón X funciona desde cualquier escena y durante una transición, sin dejar procesos huérfanos. |
| AC-010 | El bucle principal conserva un solo `pygame.time.Clock()`, una llamada a `tick(60)` por iteración y un `pygame.display.flip()` por fotograma. |
| AC-011 | No se cargan recursos externos distintos de la portada, no se importa Pymunk y no se implementan personajes, movimiento, física ni combate. |
| AC-012 | `python -m py_compile` finaliza sin errores para todos los módulos nuevos y modificados. |
| AC-013 | No existen importaciones circulares y el gestor de escenas no importa escenas concretas. |
| AC-014 | La ventana sigue midiendo 800 × 450, se titula `BARKBORN`, usa fondo negro y libera Pygame en `finally`. |
| AC-015 | La prueba manual recorre todas las opciones, los retornos al menú y la salida sin errores aparentes. |
| AC-016 | La pantalla de título muestra la portada a pantalla completa y el menú principal usa una versión desenfocada como fondo, cargando `tittle_screen.png` o sus alternativas. |
| AC-017 | La portada se escala conservando su proporción y no se deforma; si no cubre toda la ventana, las zonas restantes quedan en negro. |
| AC-018 | Las cuatro opciones del menú son legibles sobre la portada gracias al panel semitransparente y/o a la sombra del texto. |
| AC-019 | El agua se anima únicamente sobre píxeles de mar, con un movimiento suave y en bucle; personajes, logo, rocas, arena y texto permanecen estáticos y legibles. |
| AC-020 | La animación del mar avanza con `dt` y no con un desplazamiento fijo por fotograma. |
| AC-021 | Si la portada no existe o no puede cargarse, la pantalla de título y el menú se muestran sobre un fondo sólido, se informa de la advertencia y la aplicación no se cierra inesperadamente. |
| AC-022 | La prueba visual confirma que la animación no cubre personajes, logo ni menú, y que la portada no vibra ni se deforma completa. |
| AC-023 | Cualquier tecla en la pantalla de título inicia la transición al menú principal y las pulsaciones mantenidas no encadenan cambios. |

## 8. Casos límite y errores esperados

- **Pulsación mantenida:** solo se procesan eventos `KEYDOWN`; no se cambia de
  opción de forma continua por fotograma. La repetición de tecla del sistema no
  se activa explícitamente.
- **Entrada durante una transición:** se ignora para evitar activaciones
  accidentales; al terminar el fundido, el teclado vuelve a responder.
- **Cierre durante una transición:** `pygame.QUIT` tiene prioridad y debe cerrar
  la aplicación inmediatamente.
- **Cambio a la escena actual:** no debe iniciar una transición nueva.
- **Nueva solicitud de cambio durante una transición:** se ignora; el gestor no
  encadena transiciones.
- **Escape en el menú principal:** no hace nada; la salida explícita es `SALIR`
  o el botón X de la ventana.
- **Enter o Espacio en ayuda/créditos:** vuelven al menú; la transición impide
  que la misma pulsación active una opción del menú.
- **Fuente por defecto no disponible:** `pygame.font` se inicializa con
  `pygame.init()`; un error de Pygame debe propagarse al manejo existente de
  `pygame.error` y ejecutar la limpieza.
- **Texto con acentos:** los textos `CRÉDITOS` y `AYUDA` deben renderizarse
  correctamente con la fuente por defecto; el archivo fuente se guarda en UTF-8.
- **Ventana cerrada desde una pantalla secundaria:** el cierre global no depende
  de la escena activa.
- **Delta de tiempo grande en la transición:** el tiempo sobrante debe consumirse
  entre la fase de salida y la de entrada, sin reiniciar el contador ni prolongar
  la transición de forma incorrecta. La animación del mar debe seguir en bucle
  aunque `dt` sea grande.
- **Portada ausente:** si no existe `title_screen.png`, se intenta el JPEG; si
  tampoco existe, el menú se dibuja sobre fondo sólido y se muestra una
  advertencia sin abortar.
- **Portada corrupta o formato no soportado:** se captura el error de carga y se
  aplica el mismo fallback que en el caso anterior.
- **Relación de aspecto distinta:** la imagen se escala proporcionalmente y se
  centra; no se estira para ocupar toda la ventana.
- **Región del mar imprecisa:** el recorte inicial es conservador y debe
  ajustarse tras la prueba visual; no se animarán zonas con personajes, logo o
  texto.
- **Contraste insuficiente:** el panel semitransparente y la sombra de texto
  deben garantizar la legibilidad; si no, se ajusta la opacidad o la posición
  antes de aprobar la implementación.
- **Superficies por fotograma:** la portada, la capa de olas y la capa de
  transición se crean una vez y se reutilizan.

## 9. Dependencias y supuestos

- La Spec 001 está implementada y proporciona la ventana, el bucle, el cierre y
  la limpieza que esta especificación reutiliza.
- `src/main.py` seguirá siendo el único punto de entrada ejecutable.
- `src/scenes/` y `src/ui/` existen en la arquitectura y todavía no contienen
  código; esta especificación propone sus primeros módulos.
- No se crea una pila de escenas ni un sistema de pausa en esta etapa.
- No se crea un marco de pruebas automatizado porque la decisión sobre `pytest`
  sigue pendiente; se usarán compilación, revisión estática, un arnés temporal
  con Pygame simulado y pruebas manuales.
- No se modifica `docs/GDD.md`; el menú y los textos de ayuda/créditos son
  provisionales y no constituyen contenido definitivo del GDD.
- La Spec 002 amplía el alcance de la Spec 001: a partir de esta especificación,
  `src/main.py` importará módulos de `src/scenes/` y `src/ui/`. Esto no invalida
  los criterios de la Spec 001 sobre ventana, FPS, cierre y limpieza, pero
  reemplaza las exclusiones de escenas, menús y entrada de teclado para el nuevo
  incremento.
- **Estado real de la portada:** la imagen definitiva ya está en el repositorio
  como `assets/images/tittle_screen.png` (con dos `t`, tal como la incorporó el
  responsable): PNG, 1376 × 768 píxeles y 1 800 885 bytes. El código admite
  también `title_screen.png` y los JPEG como fallback, sin renombrar el archivo
  original.
- **Región del mar:** la animación se limita con una máscara generada a partir
  de los colores de agua de la propia portada dentro de una región conservadora.
  Las olas no se dibujan sobre el perro, las rocas, la arena ni la vegetación.
- **Formato de imagen:** la carga de JPEG depende del soporte de imágenes de la
  instalación de Pygame 2.6.1; si el entorno no puede cargarlo, se aplica el
  fallback de fondo sólido.
- La prueba real de fallo de display de la Spec 001 (T-014) sigue pendiente y no
  forma parte del alcance de la Spec 002.

## 10. Decisiones pendientes de aprobación

| ID | Decisión | Propuesta | Motivo |
| --- | --- | --- | --- |
| D-001 | Modelo de escenas | Una única escena activa con registro; sin pila ni pausa | Cubre el alcance mínimo y evita complejidad prematura. |
| D-002 | Transición | Fundido a negro y desde negro de 0,30 s | Da feedback visual sin recursos externos ni animaciones complejas. |
| D-003 | Escape en el menú principal | No hacer nada; salir solo con `SALIR` o el botón X | Evita cierres accidentales y mantiene una salida explícita. |
| D-004 | Instancias de escena | Crear una instancia de cada escena al arrancar y reutilizarlas | Simplifica el registro y evita recrear fuentes en cada cambio. |
| D-005 | Selección al volver al menú | Reiniciar la selección en `JUGAR` al entrar al menú | Hace el comportamiento predecible y fácil de probar. |
| D-006 | Salida con `SALIR` | Cierre inmediato y limpieza mediante `main()`; sin fundido de salida | Mantiene simple el cierre y conserva el código de salida 0. |
| D-007 | Formato de la portada | Usar `tittle_screen.png` y mantener `title_screen.png`/JPEG como fallback | Resuelta por la incorporación del PNG definitivo; el fallback conserva el arranque ante un recurso ausente. |

Si alguna de estas propuestas no se aprueba, debe ajustarse este documento antes
de implementar.

## 11. Preguntas abiertas

- ¿Se confirma el modelo de una sola escena activa sin pila?
- ¿Se confirma el fundido de 0,30 s como transición inicial?
- ¿Se confirma que Escape no cierre el juego desde el menú principal?
- ¿Se confirma que la selección del menú vuelva a `JUGAR` al entrar?
- ¿Se aprueba el uso provisional de `title_screen.jpeg` mientras no exista
  `title_screen.png`?
- ¿Se acepta que el panel del menú se sitúe a la izquierda para no cubrir el mar
  ni a los personajes, ajustando la posición tras la prueba visual?
- ¿Los textos provisionales de ayuda y créditos son suficientes para esta
  etapa?

## 12. Aprobación

Estado actual: **Borrador (DRAFT)** con implementación realizada. La
especificación no se considera formalmente aprobada: D-001 a D-006 siguen
pendientes de confirmación expresa. D-007 queda resuelta por la incorporación de
`tittle_screen.png`.

## 13. Estado de implementación y verificación

Implementación realizada el 2026-12-01 con Python 3.13.17 y Pygame 2.6.1.

Archivos creados:

- `src/scenes/scene.py`, `scene_manager.py`, `title_scene.py`,
  `main_menu_scene.py`, `help_scene.py`, `credits_scene.py`, `game_scene.py`,
  `__init__.py`.
- `src/ui/theme.py`, `text.py`, `menu.py`, `title_background.py`,
  `__init__.py`.

Archivo modificado: `src/main.py`.

Verificación ejecutada:

- `python -m py_compile` sobre todos los módulos: sin errores.
- Arnés headless con `SDL_VIDEODRIVER=dummy`: navegación circular, activación
  con Enter/Espacio, Escape en menú sin efecto, reinicio de selección, cambios
  de escena, entradas ignoradas durante el fundido, `dt` grande que completa la
  transición en un fotograma, `QUIT` durante el fundido y `SALIR`.
- Portada: 800 × 447 centrada, proporción conservada.
- Olas: avance proporcional a `dt`, sin retroceso con `dt` negativo y sin
  dibujarse fuera del agua (1 232 píxeles modificados de 36 400 en la región,
  todos sobre mar).
- Fallback: sin portada se activa el fondo sólido, aparece el aviso y la
  aplicación no falla.
- `run_game()` ejecutado con eventos simulados: termina correctamente al recibir
  `QUIT`.

Pendiente:

- Aprobación formal de D-001 a D-006.
- Ejecución manual en una ventana real (T-024).
- Cierre documental de `README.md`, `docs/SDD/architecture.md` y
  `docs/SDD/decisions.md` (T-026).
