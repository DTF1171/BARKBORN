# Plan técnico — 002-scene-management

| Campo | Valor |
| --- | --- |
| Especificación | `002-scene-management` |
| Estado | **Borrador (DRAFT)** — pendiente de aprobación |
| Enfoque | Sistema de escenas con una escena activa, menú principal sobre portada, animación localizada del mar y transiciones por fundido |
| Archivos de código previstos | `src/main.py`, `src/scenes/`, `src/ui/` |
| Depende de | `001-game-window` (implementada) |

## 1. Resumen

La propuesta añade una capa pequeña de escenas sobre el bucle actual. Cada
escena implementa una interfaz común para procesar eventos, actualizar su estado
y dibujarse. Un `SceneManager` mantiene la escena activa, recibe las órdenes de
cambio o salida y aplica una transición de fundido a negro.

`src/main.py` conserva la ventana, el reloj, el cierre global y la limpieza, pero
delega los eventos y el dibujo en el gestor. El registro de escenas se construye
en el punto de entrada para que el gestor no dependa de las escenas concretas.

No se implementa gameplay: la escena `JUGAR` es un placeholder y las pantallas
`AYUDA` y `CRÉDITOS` contienen texto provisional. El menú principal usa la
portada como fondo, presenta las opciones en un panel semitransparente y anima
solo la región del mar con una capa procedural actualizada por `dt`.

## 2. Estado de partida

`src/main.py` ya contiene:

- Constantes `WINDOW_WIDTH`, `WINDOW_HEIGHT`, `WINDOW_SIZE`, `WINDOW_TITLE`,
  `FPS` y `BACKGROUND_COLOR`.
- `create_window()`, que crea la ventana de 800 × 450 y establece el título.
- `process_events()`, que solo atiende `pygame.QUIT`.
- `run_game()`, con un `Clock`, `fill()`, `flip()` y `tick(FPS)`.
- `main()`, con `pygame.init()`, captura de `pygame.error`, `pygame.quit()` en
  `finally` y códigos de salida 0/1.

La Spec 002 modifica este archivo para sustituir el procesamiento de eventos
plano por la delegación al gestor de escenas y para dibujar la escena activa.

## 3. Archivos previstos

### 3.1 Archivos nuevos

| Archivo | Propósito |
| --- | --- |
| `src/scenes/__init__.py` | Marcar `scenes` como paquete y reexportar la interfaz pública. Sin lógica. |
| `src/scenes/scene.py` | `SceneName`, `SceneAction`, `SceneCommand` y la clase base `Scene`. |
| `src/scenes/scene_manager.py` | Registro, escena activa, delegación de eventos, actualización y transición. |
| `src/scenes/main_menu_scene.py` | Menú principal y mapeo de opciones a comandos. |
| `src/scenes/title_scene.py` | Pantalla de título a pantalla completa; cualquier tecla pasa al menú. |
| `src/scenes/help_scene.py` | Pantalla provisional de ayuda. |
| `src/scenes/credits_scene.py` | Pantalla provisional de créditos. |
| `src/scenes/game_scene.py` | Escena de juego provisional, sin gameplay. |
| `src/ui/__init__.py` | Marcar `ui` como paquete y reexportar componentes públicos. Sin lógica. |
| `src/ui/menu.py` | Componente de menú vertical con navegación y dibujo. |
| `src/ui/text.py` | Utilidad para renderizar texto centrado y texto con sombra. |
| `src/ui/theme.py` | Colores y constantes visuales compartidas. |
| `src/ui/title_background.py` | Carga y escalado de la portada, fallback y animación procedural del mar. |

### 3.2 Archivos modificados

| Archivo | Cambio previsto |
| --- | --- |
| `src/main.py` | Construir el gestor, delegar eventos, actualizar/dibujar la escena y conservar reloj, cierre y limpieza. |
| `README.md` | Actualizar el estado y las instrucciones de ejecución al cerrar la especificación. |
| `docs/SDD/architecture.md` | Reflejar `src/scenes/`, `src/ui/` y el flujo con escenas al cerrar la especificación. |
| `docs/SDD/decisions.md` | Registrar la decisión de escenas/transiciones si se aprueba un ADR o una nota de decisión. |
| `specs/002-scene-management/spec.md` | Registrar resultados y cambiar el estado solo tras la verificación. |
| `specs/002-scene-management/tasks.md` | Actualizar el progreso durante la implementación y el cierre. |

### 3.3 Archivos que no se modifican

- `requirements.txt`: no se añaden dependencias.
- `docs/GDD.md`: el contenido de menús y créditos es provisional.
- `src/entities/`, `src/systems/`, `data/`: fuera de alcance.
- `assets/`: solo se lee la portada; no se modifica, recorta, renombra ni
  sustituye la imagen original, y no se añaden otros recursos.
- `tests/`: no se añade un marco de pruebas mientras `pytest` siga pendiente.

## 4. Diseño propuesto

### 4.1 Interfaz de escena

`src/scenes/scene.py` define los tipos compartidos:

```text
SceneName: MAIN_MENU | HELP | CREDITS | GAME
SceneAction: CHANGE | QUIT
SceneCommand: acción + destino opcional
```

`SceneCommand` será inmutable y ofrecerá constructores para cambio de escena y
para salida. La clase base `Scene` tendrá:

```text
Scene
  on_enter() -> None          # opcional, sin efecto por defecto
  on_exit() -> None           # opcional, sin efecto por defecto
  handle_event(event) -> SceneCommand | None
  update(dt) -> None
  draw(surface) -> None
```

Las tres últimas operaciones serán abstractas. Las escenas concretas no
importarán el gestor; devolverán comandos que `SceneManager` interpretará.

### 4.2 Gestor de escenas

`SceneManager` recibirá:

- Un mapa `SceneName -> Scene` con todas las escenas registradas.
- La escena inicial.
- El tamaño de la superficie para preparar la capa de transición.

Responsabilidades:

- Llamar a `on_enter()` de la escena inicial.
- Delegar `handle_event()` en la escena activa cuando no hay transición.
- Interpretar `SceneCommand`:
  - `CHANGE`: iniciar transición al destino.
  - `QUIT`: devolver `False` para que el bucle termine.
- Devolver `True` mientras la aplicación deba seguir ejecutándose.
- Atender `pygame.QUIT` antes que cualquier otra lógica.
- Ignorar entradas mientras hay una transición activa.
- Llamar a `update(dt)` y `draw(surface)` de la escena activa.
- Aplicar el fundido sobre la escena dibujada.

El gestor no importará `MainMenuScene`, `HelpScene`, `CreditsScene` ni
`GameScene`; el registro se compone en `src/main.py`. Esto evita dependencias
circulares y mantiene el gestor reutilizable.

### 4.3 Transición por fundido

Constante propuesta: `TRANSITION_HALF_SECONDS = 0.15`, para unos 0,30 s totales.

El estado se guarda con un acumulador por fase (`tiempo_salida` y
`tiempo_entrada`), no con un único contador que se reinicie a cero. El tiempo
sobrante de un `dt` grande se consume en la fase siguiente, de modo que la
transición ni se alarga ni se bloquea.

```text
change_scene(destino)
  si destino == escena activa o ya hay transición: ignorar
  guardar destino pendiente
  fase = salida
  tiempo_salida = 0
  tiempo_entrada = 0

update(dt)
  si dt < 0: dt = 0
  si no hay transición:
      escena_activa.update(dt)
      devolver

  # la escena activa sigue animándose durante el fundido
  escena_activa.update(dt)

  restante = dt
  mientras hay transición y restante > 0:
      si fase == salida:
          consumo = min(restante, mitad - tiempo_salida)
          tiempo_salida += consumo
          restante -= consumo
          si tiempo_salida >= mitad - EPSILON:
              escena_activa.on_exit()
              escena_activa = escenas[destino]
              escena_activa.on_enter()
              fase = entrada
      si fase == entrada:
          consumo = min(restante, mitad - tiempo_entrada)
          tiempo_entrada += consumo
          restante -= consumo
          si tiempo_entrada >= mitad - EPSILON:
              fase = ninguna
              destino = None
              si restante > 0:
                  escena_activa.update(restante)
              restante = 0
```

Reglas asociadas:

- `dt` procede de `clock.tick(FPS) / 1000.0`; no se reinicia el contador al
  cambiar de fase.
- Si `dt` supera la duración total, la transición termina en el mismo fotograma
  y el sobrante se aplica como actualización de la escena nueva.
- `EPSILON = 1e-6` evita bucles infinitos por errores de coma flotante.
- El bucle consume como máximo las dos fases de una transición; una nueva
  solicitud durante la transición se ignora y no encadena fundidos.
- No se recorta `dt` para la transición, porque eso prolongaría el fundido de
  forma artificial; el desbordamiento se gestiona con el bucle anterior.

`draw(surface)`:

```text
draw(surface)
  escena_activa.draw(surface)
  si hay transición:
      si fase == salida:  progreso = tiempo_salida / mitad
      si fase == entrada: progreso = 1 - tiempo_entrada / mitad
      alfa = round(255 * clamp(progreso, 0, 1))
      capa.fill((0, 0, 0, alfa))
      surface.blit(capa, (0, 0))
```

La capa de transición se crea una sola vez con `pygame.SRCALPHA` y se reutiliza;
`fill()` y `blit()` no reservan superficies nuevas por fotograma.

### 4.4 Menú principal

`MainMenuScene` utiliza `src/ui/menu.py` y define las opciones en este orden:

| Opción | Acción |
| --- | --- |
| `JUGAR` | `SceneCommand.change(SceneName.GAME)` |
| `AYUDA` | `SceneCommand.change(SceneName.HELP)` |
| `CRÉDITOS` | `SceneCommand.change(SceneName.CREDITS)` |
| `SALIR` | `SceneCommand.quit()` |

La opción seleccionada se dibuja con el prefijo `> ` y color de acento; las
demás usan un prefijo de dos espacios y color normal. El componente `Menu`
mantiene el índice, envuelve la selección y expone `selected_item`.

Legibilidad sobre la portada:

- El menú se dibuja sobre un panel vertical semitransparente (por ejemplo,
  negro con alfa cercano a 160) situado a la izquierda de la ventana, con
  márgenes internos y esquinas rectas.
- Cada etiqueta se renderiza dos veces: una sombra negra desplazada uno o dos
  píxeles y el texto principal encima. La sombra no crea superficies nuevas por
  fotograma; se reutilizan las ya renderizadas.
- El panel no cubre la zona del mar ni el centro de la ilustración, para no
  ocultar personajes ni interferir con la animación.
- Si tras la prueba visual el contraste es insuficiente, se ajusta la opacidad
  del panel o el tamaño del texto antes de aprobar la implementación.

`on_enter()` reinicia la selección en `JUGAR`, según la decisión propuesta
D-005, para que el comportamiento sea predecible al volver de otra pantalla.

### 4.5 Pantalla de título y portada

`src/ui/title_background.py` encapsula la carga, el escalado, el desenfoque
opcional y la animación del agua. `TitleScene` lo usa sin desenfoque y
`MainMenuScene` con `blur=True`.

Carga:

- Rutas en orden: `assets/images/tittle_screen.png` (nombre real del recurso),
  `assets/images/title_screen.png`, `tittle_screen.jpeg` y `title_screen.jpeg`.
- La ruta se resuelve desde la raíz del proyecto, no desde el directorio de
  trabajo actual.
- Se capturan `pygame.error`, `FileNotFoundError` y `OSError`. Si todas las
  rutas fallan, `disponible = False`, se guarda el motivo en `aviso` y se usa un
  fondo sólido.
- La carga y el escalado ocurren una sola vez.

Escalado:

- `escala = min(800 / ancho, 450 / alto)`; nunca se estira la imagen.
- `smoothscale` una vez al tamaño resultante y centrado entero.
- Para 1376 × 768 la escala es `800 / 1376 ≈ 0,581`, el resultado es 800 × 447 y
  quedan bandas negras de 1-2 px arriba y abajo.

Pantalla de título:

- Portada a pantalla completa con las olas animadas.
- Cualquier `KEYDOWN` inicia el fundido hacia `MAIN_MENU`; las pulsaciones
  siguientes se ignoran mientras dura la transición.
- Si falta la portada, muestra un aviso y el texto «Pulsa cualquier tecla para
  continuar» sobre el fondo sólido.

Menú principal:

- Reutiliza la portada desenfocada: reducción a 1/12 y reampliación con
  `smoothscale`, calculada una sola vez.
- Se aplica un velo oscuro (alfa 80) y el panel semitransparente para que el
  texto del arte no compita con las opciones.
- La animación del mar se mantiene, con intensidad reducida al 55 % para no
  destacar sobre el fondo desenfocado.

### 4.6 Animación localizada del mar

Objetivo: dar vida solo al agua, sin tocar la ilustración ni crear superficies
por fotograma.

Enfoque implementado:

1. Se define una región amplia (`SEA_REGION`) que contiene el mar frente a la
   playa, incluidos personajes y rocas en su interior.
2. En la inicialización se construye una **máscara de agua** muestreando la
   portada cada 2 px y marcando como agua los píxeles con `azul > 120`,
   `azul > rojo + 30` y `verde > rojo + 20`. La máscara se suaviza con
   `smoothscale` para fundir las olas con la orilla y los contornos.
3. Se crea una única capa `SRCALPHA` del tamaño de la región. En cada
   `update(dt)` se limpia y se redibujan cuatro líneas sinusoidales cuya fase
   depende del tiempo acumulado (`16 px/s`). Después se multiplica la capa por
   la máscara con `BLEND_RGBA_MULT`.
4. `draw()` hace un solo blit de la portada y otro de la capa, recortada a la
   región con `set_clip()`.

Detalles:

- La máscara es estática, así que las olas solo aparecen sobre píxeles de agua y
  nunca sobre el perro, las rocas, la arena o la vegetación.
- No se desplaza la capa completa: se anima la fase de las ondas, de modo que la
  máscara permanece alineada con la imagen.
- No se crean superficies nuevas por fotograma; se reutilizan la capa y la
  máscara, y solo se redibujan líneas sobre la capa existente.
- La animación sigue avanzando durante el fundido porque `update(dt)` se llama
  también con transición activa.
- En el menú la capa se genera desde la portada desenfocada y con intensidad
  reducida, para integrarse con el fondo.

### 4.7 Pantallas secundarias

| Escena | Contenido mínimo | Salida |
| --- | --- | --- |
| `HelpScene` | Título `AYUDA`, instrucciones de navegación y aviso de contenido provisional. | Escape, Enter o Espacio vuelven al menú. |
| `CreditsScene` | Título `CRÉDITOS`, nombre del proyecto, equipo y motor; aviso de contenido provisional. | Escape, Enter o Espacio vuelven al menú. |
| `GameScene` | Título `JUEGO`, mensaje `ESCENA PROVISIONAL`, aviso de que no hay personajes, movimiento, física ni combate. | Escape vuelve al menú. |

Todos los textos se dibujan con `pygame.font.Font(None, tamaño)` y la utilidad de
texto centrado. No se carga ningún archivo de fuente, imagen o sonido; solo el
menú principal usa la portada.

### 4.8 Contenido visual propuesto

- Pantalla de título con la portada completa y las olas animadas; cualquier
  tecla pasa al menú.
- Menú principal con la portada desenfocada, velo oscuro, panel semitransparente
  a la izquierda con el título `BARKBORN` y las cuatro opciones.
- Opción seleccionada con prefijo `> `, color de acento y sombra de texto.
- Pie del menú con la ayuda de teclas: `FLECHAS o W/S: MOVER`,
  `ENTER/ESPACIO: SELECCIONAR`.
- Pantallas secundarias con fondo negro, título, líneas de texto y pie
  `ESC: VOLVER AL MENÚ`.
- Sin animaciones adicionales aparte del fundido y de la capa del mar.

## 5. Integración con `src/main.py`

### 5.1 Construcción del gestor

`src/main.py` importará la interfaz, el gestor y las escenas concretas. Una
función de composición construirá el registro:

```text
create_scene_manager(screen):
    escenas = {
        TITLE: TitleScene(),
        MAIN_MENU: MainMenuScene(),
        HELP: HelpScene(),
        CREDITS: CreditsScene(),
        GAME: GameScene(),
    }
    return SceneManager(escenas, TITLE, screen.get_size())
```

La creación de fuentes ocurre después de `pygame.init()`, dentro de
`run_game()`, para que `pygame.font` esté disponible. `TitleScene()` y
`MainMenuScene()` construyen su `TitleBackground` en el constructor; como el
gestor se crea después de `pygame.init()`, `pygame.image` también está disponible
y la portada se carga una sola vez por escena. Si la imagen falla, la escena
queda marcada como no disponible y se usa el fondo sólido con aviso.

### 5.2 Procesamiento de eventos

`process_events()` conservará su nombre, pero recibirá el gestor:

```text
process_events(scene_manager):
    para cada evento en pygame.event.get():
        si scene_manager.handle_event(evento) es False:
            devolver False
    devolver True
```

`SceneManager.handle_event()` atenderá primero `pygame.QUIT`, después ignorará
eventos durante una transición y finalmente delegará en la escena activa.

### 5.3 Bucle principal

```text
run_game(screen):
    clock = pygame.time.Clock()
    scene_manager = create_scene_manager(screen)
    running = True

    mientras running:
        dt = clock.tick(FPS) / 1000.0
        running = process_events(scene_manager)
        si no running:
            salir del bucle
        scene_manager.update(dt)
        screen.fill(BACKGROUND_COLOR)
        scene_manager.draw(screen)
        pygame.display.flip()
```

Se conserva un único `Clock` y una única llamada a `tick(FPS)` por iteración. El
`fill()` y el `flip()` siguen en el bucle principal, no en las escenas.

### 5.4 Mensaje de error

El mensaje de `main()` se generaliza de “no se pudo inicializar la ventana” a
`BARKBORN: error de Pygame: ...`, porque ahora también pueden fallar la creación
de fuentes o la composición de escenas. La captura sigue siendo
`except pygame.error`, con `pygame.quit()` en `finally` y código 1.

### 5.5 Contrato con la Spec 001

| Elemento de la Spec 001 | Tratamiento en la Spec 002 |
| --- | --- |
| Ventana de 800 × 450 y título `BARKBORN` | Sin cambios. |
| Bucle a 60 FPS con un `Clock` y `tick(60)` | Sin cambios; se añade `dt` para las transiciones. |
| `pygame.QUIT` cierra la aplicación | Se conserva, ahora delegado en el gestor y válido en cualquier escena. |
| `pygame.quit()` en `finally` | Sin cambios. |
| Fondo negro | Sin cambios; lo pinta el bucle principal y se ve en las bandas de la portada y en el fallback. |
| Sin recursos externos | Se autoriza únicamente la portada como imagen; el texto usa la fuente por defecto de Pygame. |
| Sin Pymunk, personajes, física ni combate | Sin cambios; la escena de juego es un placeholder. |
| `py_compile` sin errores | Se amplía a todos los módulos nuevos. |

La exclusión de escenas, menús y entrada de teclado de la Spec 001 queda
reemplazada por esta especificación para el nuevo incremento; los criterios de
ventana, rendimiento, cierre y limpieza siguen vigentes.

## 6. Coherencia con la arquitectura

| Regla de `docs/SDD/architecture.md` | Cumplimiento propuesto |
| --- | --- |
| `src/scenes/` gestiona escenas y estados. | `SceneManager` y las cuatro escenas viven en `src/scenes/`. |
| `src/ui/` presenta información y no modifica gameplay. | `Menu`, `text`, `theme` y `title_background` solo dibujan y gestionan el fondo y la selección visual. |
| `scenes/` puede usar `ui/`. | Las escenas usan componentes de `ui/`. |
| `systems/` no depende de `scenes/`. | No se añade lógica a `systems/`. |
| No hay importaciones circulares. | `SceneManager` no importa escenas concretas; `main.py` compone el registro. |
| `src/main.py` es el punto de entrada. | Sigue siéndolo y conserva la inicialización y limpieza. |
| `assets/` y `data/` no contienen código. | `data/` no se usa; `assets/` solo se lee para cargar la portada, sin modificarse. |
| `tests/` usa interfaces públicas. | No se añaden pruebas persistentes sin un marco aprobado. |

## 7. Estrategia de verificación

### 7.1 Verificación estática

- `python -m py_compile` sobre todos los módulos nuevos y `src/main.py`.
- Revisión de imports: sin `pymunk`, sin `data/`, sin sonidos ni fuentes
  externas; la única lectura de `assets/` es la portada.
- Revisión de que solo existe un `pygame.time.Clock()` y una llamada a
  `clock.tick(FPS)` en `src/main.py`.
- Revisión de que `pygame.quit()` sigue en `finally`.
- Revisión del grafo de imports para descartar ciclos.

### 7.2 Pruebas de lógica con Pygame simulado

Con un doble de prueba de Pygame, sin instalar dependencias:

- Navegación del menú: arriba, abajo, W, S y salto circular.
- Activación con Enter, Espacio y Enter numérico.
- Mapeo de las cuatro opciones a los comandos correctos.
- `SceneManager.handle_event()` devuelve `False` ante `pygame.QUIT` y ante
  `SceneCommand.quit()`.
- Cambio de escena: la escena activa cambia al completar la fase de salida.
- Entradas ignoradas durante la transición.
- `update(dt)` completa la transición con un delta grande.
- `draw()` dibuja la escena y la capa de transición sin errores.
- `MainMenuScene.on_enter()` reinicia la selección en `JUGAR`.
- `TitleBackground` calcula una escala proporcional para 1376 × 768 y no deforma
  la imagen (800 × 447 centrada).
- La máscara de agua no marca al perro, las rocas, la arena ni la vegetación.
- La pantalla de título inicia el cambio al menú con cualquier `KEYDOWN`.
- El menú principal usa la portada desenfocada y el velo oscuro.
- Con la portada ausente o con un doble de `pygame.image.load` que lanza
  `pygame.error`, `disponible` es `False` y `draw()` no falla.
- `TitleBackground.update(dt)` avanza la fase del mar en proporción a `dt` y la
  envuelve con módulo, incluido un `dt` grande.
- Llamadas sucesivas a `draw()` de la portada no crean superficies nuevas.
- La transición consume el sobrante de un `dt` mayor que la duración total y
  termina en el mismo fotograma.

### 7.3 Prueba manual

1. Ejecutar `python src/main.py` desde la raíz.
2. Comprobar que aparece el menú con la portada de fondo, el título y las cuatro
   opciones.
3. Recorrer todas las opciones con flechas y W/S, comprobando el salto circular.
4. Activar `AYUDA` y volver con Escape, Enter y Espacio.
5. Activar `CRÉDITOS` y volver con Escape, Enter y Espacio.
6. Activar `JUGAR`, comprobar el placeholder y volver con Escape.
7. Activar `SALIR` y comprobar que el proceso termina sin traza de error y con
   código 0.
8. Cerrar la ventana con X desde el menú y desde una pantalla secundaria.
9. Observar el fundido y comprobar que las entradas no se activan durante la
   transición.
10. Comprobar visualmente que las cuatro opciones son legibles sobre la portada
    y que el panel no cubre el mar ni a los personajes.
11. Observar el agua: debe moverse de forma suave y en bucle solo en la región
    del mar, sin vibrar el logo, los personajes ni el texto; ajustar los límites
    del recorte si invade alguna zona.
12. Comprobar que la portada conserva su proporción y que las bandas negras son
    correctas, sin deformación de la imagen.
13. Verificar el fallback con la prueba automática de recurso ausente; no se
    renombra ni se mueve la imagen original.
14. Comprobar que la ventana sigue midiendo 800 × 450 y se titula `BARKBORN`.

### 7.4 Limitaciones del entorno

El entorno de verificación disponible puede no tener Pygame instalado. En ese
caso se ejecutarán compilación, análisis estático y el arnés simulado; las
pruebas manuales quedarán pendientes y no se marcarán como superadas. Además, la
portada definitiva en PNG no está en el repositorio: mientras no se incorpore, la
verificación visual se hará sobre el JPEG y quedará registrada como provisional.

## 8. Riesgos y mitigaciones

| Riesgo | Impacto | Mitigación |
| --- | --- | --- |
| Refactorizar `src/main.py` rompe el cierre o la limpieza de la Spec 001. | Regresión funcional. | Conservar `try/finally`, `pygame.QUIT`, un solo `Clock` y probar el flujo normal y la interrupción. |
| Importaciones circulares entre escenas y gestor. | Fallo de importación. | El gestor solo depende de la interfaz; `main.py` compone el registro. |
| Entradas durante la transición activan opciones accidentalmente. | Navegación impredecible. | Ignorar eventos salvo `pygame.QUIT` mientras la transición esté activa. |
| El fundido se queda bloqueado con un delta grande. | Aplicación aparentemente congelada. | Completar fases por tiempo y no por número de fotogramas. |
| La fuente por defecto no cubre acentos. | Texto incorrecto en `CRÉDITOS`. | Verificar visualmente; si falla, usar textos sin acento solo como contingencia aprobada. |
| La selección del menú no es visible. | Mala experiencia de usuario. | Prefijo `> `, color de acento y prueba manual. |
| El alcance deriva a gameplay. | Especificación inmanejable. | `GameScene` solo muestra texto; cualquier mecánica requiere otra especificación. |
| No hay Pygame en el entorno de verificación. | Pruebas manuales no ejecutables. | Usar compilación y doble de prueba; dejar las pruebas manuales pendientes. |
| No hay marco de pruebas automatizado. | Menor cobertura persistente. | Arnés temporal con Pygame simulado y pruebas manuales; no se añade `pytest` sin decisión. |
| La escena conserva estado inesperado al volver. | Menú en una opción distinta. | Reiniciar la selección en `on_enter()` según D-005. |
| El recurso usa un nombre con error tipográfico (`tittle_screen.png`). | La carga fallaría si solo se busca `title_screen.png`. | El código prueba ambas variantes y no renombra el archivo original. |
| La región del mar invade personajes o texto. | Animación que tapa la ilustración. | Máscara de agua derivada de la portada, `set_clip()` estricto y ajuste tras la prueba visual. |
| La animación consume CPU o memoria. | Caída de FPS. | Una sola capa pre-renderizada, blit doble y ninguna superficie nueva por fotograma. |
| El panel tapa el mar o a los personajes. | Pérdida de la composición visual. | Panel a la izquierda, ancho limitado y ajuste tras la prueba visual. |
| La portada tarda en cargarse. | Arranque lento. | Carga y escalado una sola vez al construir la escena del menú. |

## 9. Decisiones pendientes

Las decisiones D-001 a D-007 de `spec.md` requieren aprobación antes de
implementar:

- Una sola escena activa, sin pila.
- Fundido de 0,30 s.
- Escape sin efecto en el menú principal.
- Instancias de escena reutilizadas.
- Selección reiniciada en `JUGAR` al entrar al menú.
- Salida inmediata con `SALIR`, sin fundido de salida.
- Uso de `title_screen.png` cuando exista y del JPEG actual como fallback
  provisional.

## 10. Secuencia de implementación propuesta

1. Aprobar `spec.md`, `plan.md` y `tasks.md`.
2. Crear la interfaz de escena y el gestor con la transición corregida.
3. Crear los componentes de interfaz, el menú y el panel de contraste.
4. Implementar `TitleBackground`: carga, escalado proporcional y fallback.
5. Implementar la capa de olas y su animación con `dt` y recorte.
6. Crear e integrar las cuatro escenas, usando la portada en el menú.
7. Integrar el gestor en `src/main.py`.
8. Ejecutar compilación, revisión estática y pruebas con Pygame simulado.
9. Ejecutar la prueba manual completa, incluida la verificación visual.
10. Ajustar los límites del mar y el contraste tras la prueba visual.
11. Actualizar `tasks.md` y `spec.md` con resultados reales.
12. Actualizar la documentación general solo con autorización.
13. Cambiar el estado a **Implementada** únicamente cuando corresponda.
