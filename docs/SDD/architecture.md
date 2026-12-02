# Arquitectura — BARKBORN

## 1. Alcance

Este documento describe la arquitectura **implementada** de BARKBORN: módulos,
responsabilidades, dependencias, flujo de escenas, simulación, datos y pruebas.
La versión entregada es un juego completo de cuatro niveles con menús, combate,
compañeros, persistencia y arte procedural.

## 2. Árbol del proyecto

```text
BARKBORN/
├── assets/
│   ├── images/
│   │   ├── tittle_screen.png        # portada maestra de referencia
│   │   ├── profile_dahiana.png      # retrato real de Dahiana para el HUD (209 × 128)
│   │   ├── screens/                 # fondos ilustrados de todas las escenas
│   │   │   ├── main_menu_bg.jpg     # 1376 × 768; el PNG solicitado no existe
│   │   │   ├── level_select_bg.png
│   │   │   ├── help_bg.png
│   │   │   ├── scores_bg.png
│   │   │   ├── credits_bg.png
│   │   │   └── apolo_luna.png       # selector de compañero (2702 × 1536)
│   │   └── stages/                  # fondos ilustrados de los cuatro niveles
│   │       ├── stage_01_costa/background.png
│   │       ├── stage_02_amazonas/background.png
│   │       ├── stage_03_paramo/background.png
│   │       └── stage_04_tatacoa/background.png
│   └── sounds/                      # efectos WAV generados
├── data/
│   └── scores.json                  # hasta 10 récords persistentes
├── docs/
│   ├── GDD.md
│   ├── GDD_BARKBORN.docx
│   ├── DEMO_VIDEO.md
│   ├── MUSICA.md                    # fuentes de música libre de regalías
│   ├── CHECKLIST_ENTREGA.md
│   ├── screenshots/                 # 17 capturas de evidencia
│   └── SDD/
│       ├── requirements.md
│       ├── architecture.md
│       ├── decisions.md
│       └── visual-asset-pipeline.md
├── niveles/
│   ├── level_01_pacifico.json
│   ├── level_02_amazonas.json
│   ├── level_03_paramo.json
│   └── level_04_tatacoa.json
├── specs/
│   └── 001-game-window/
├── src/
│   ├── main.py
│   ├── entities/
│   │   ├── player.py
│   │   ├── companion.py
│   │   ├── enemy.py
│   │   └── projectile.py
│   ├── scenes/
│   │   ├── scene.py
│   │   ├── scene_manager.py
│   │   ├── title_scene.py
│   │   ├── main_menu_scene.py
│   │   ├── level_select_scene.py
│   │   ├── game_scene.py
│   │   ├── help_scene.py
│   │   ├── credits_scene.py
│   │   └── scores_scene.py
│   ├── systems/
│   │   ├── input_state.py
│   │   ├── physics.py
│   │   ├── camera.py
│   │   ├── graphics.py
│   │   ├── particles.py
│   │   ├── audio.py
│   │   └── score_storage.py
│   ├── ui/
│   │   ├── theme.py
│   │   ├── text.py
│   │   ├── assets.py                # carga/caché de imágenes y escalado cover
│   │   ├── components.py            # paneles, botones, tarjetas e iconos
│   │   ├── menu.py
│   │   ├── hud.py
│   │   └── title_background.py
│   └── world/
│       ├── game_world.py
│       ├── level.py
│       ├── background.py
│       └── level_loader.py
├── tests/
│   ├── test_gameplay.py             # 10 pruebas Fase 003
│   ├── test_campaign.py             # 13 pruebas de campaña y gráficos
│   ├── test_backgrounds.py          # 8 pruebas de fondos, cámara, bordes y salto
│   └── test_interfaces.py           # 9 pruebas de Fase 004B
├── tools/
│   ├── capture_screenshots.py
│   └── build_gdd_docx.py
├── README.md
└── requirements.txt
```

## 3. Responsabilidad de cada módulo

### 3.1 Entrada y bucle

| Archivo | Responsabilidad |
| --- | --- |
| `src/main.py` | Inicializa Pygame, crea la ventana, registra las escenas, ejecuta el bucle a 60 FPS y cierra ordenadamente. |
| `src/scenes/scene.py` | Contrato base de escena, comandos (`SceneCommand`), nombres (`SceneName`) y estado de sesión (`SESSION`). |
| `src/scenes/scene_manager.py` | Escena activa, transición por fundido, reenvío de eventos y actualización/dibujo. |

El bucle principal delega en `SceneManager`, que mantiene una sola escena
activa. Los cambios de escena se solicitan con comandos y se aplican con un
fundido de 0.15 s por mitad.

### 3.2 Escenas

| Escena | Función |
| --- | --- |
| `TitleScene` | Portada a pantalla completa con olas animadas; cualquier tecla avanza. |
| `MainMenuScene` | Portada ilustrada, seis botones de madera, teclado/ratón y animación. |
| `LevelSelectScene` | Cuatro tarjetas con miniaturas reales; fija `SESSION.start_level`. |
| `GameScene` | Selección ilustrada Apolo/Luna, partida, pausa, reinicio, derrota, nivel completado y victoria. |
| `HelpScene` | Cinco paneles de controles: movimiento, salto, disparo, habilidades y navegación. |
| `CreditsScene` | Equipo, tecnologías y agradecimientos sobre el atardecer oficial. |
| `ScoresScene` | Tabla real de `data/scores.json`, podio visual y estado vacío. |

`GameScene` es el orquestador de la campaña:

- `on_enter()` consume `SESSION.start_level` y crea o reinicia `GameWorld`.
- `_start(kind)` inicia la partida con Apolo o Luna.
- `_advance_level()` llama a `GameWorld.next_level()` o marca la victoria.
- `_save_run(outcome)` guarda el récord una sola vez.
- `update(dt, intent)` simula salvo en pausa o victoria.
- `draw(surface)` dibuja el mundo y los overlays.

### 3.3 Mundo y simulación

| Archivo | Responsabilidad |
| --- | --- |
| `world/game_world.py` | Dueño de la simulación: jugadora, compañero, enemigos, proyectiles, partículas, cámara, puntaje, tiempo, estados y reglas. |
| `world/level.py` | Carga visual del nivel: fondo ilustrado (o respaldo procedural), plataformas, cajas, puentes, peligros, checkpoints y portal. |
| `world/background.py` | Carga con caché, escalado uniforme, recorte inferior y capas del fondo por nivel. |
| `world/level_loader.py` | Lee `niveles/*.json`, valida campos, aplica valores por defecto y expone metadatos para el selector. |

`GameWorld` se construye con un índice de nivel (`GameWorld(0)` por defecto).
`start(kind)` pasa a `PLAYING`; `reset()` vuelve a `SELECT`; `restart()` restaura
el estado inicial del nivel; `next_level()` conserva salud y puntaje.

### 3.4 Entidades

| Archivo | Responsabilidad |
| --- | --- |
| `entities/player.py` | Dahiana: movimiento, salto, disparo, salud, invulnerabilidad, escudo, dibujo cartoon. |
| `entities/companion.py` | Apolo y Luna: seguimiento, salto automático, habilidad y dibujo. |
| `entities/enemy.py` | Cuatro arquetipos con patrulla, ataque a distancia, daño, barra de vida y dibujo. |
| `entities/projectile.py` | Proyectil de energía de Dahiana y orbe arcano enemigo. |

Las entidades no conocen las escenas. Reciben `solids`, `bounds` y, cuando
corresponde, una referencia al jugador. Su estado se expone con propiedades
públicas (`alive`, `score_value`, `cooldown`, etc.) para que el mundo aplique las
reglas.

### 3.5 Sistemas

| Archivo | Responsabilidad |
| --- | --- |
| `systems/input_state.py` | Intención normalizada: eje, salto, disparo y habilidad. |
| `systems/physics.py` | Gravedad, velocidad límite, movimiento hacia un objetivo y colisión AABB por ejes. |
| `systems/camera.py` | Seguimiento suave, recorte a los límites del nivel y transformación de coordenadas. |
| `systems/graphics.py` | Bresenham, punto medio, Bézier cuadrática/cúbica y transformaciones afines 2D. |
| `systems/particles.py` | Partículas de impactos, muertes, recogidas y habilidades. |
| `systems/audio.py` | Síntesis WAV, carga de efectos y reproducción tolerante a fallos. |
| `systems/score_storage.py` | Lectura, orden, recorte y escritura atómica de `data/scores.json`. |

### 3.6 Interfaz

| Archivo | Responsabilidad |
| --- | --- |
| `ui/theme.py` | Colores, tamaños, fuentes base y constantes de transición. |
| `ui/text.py` | Renderizado de texto con sombra y utilidades de centrado. |
| `ui/assets.py` | Carga única, caché por ruta/tamaño, conversión, escalado *cover*, retratos circulares y fallbacks de pantalla. |
| `ui/components.py` | `Panel`, `Button`, `LevelCard` e iconos pre-renderizados reutilizables. |
| `ui/menu.py` | Menú vertical histórico conservado por compatibilidad. |
| `ui/hud.py` | HUD compacto estilo cristal, retrato real de Dahiana, selector Apolo/Luna y overlays. |
| `ui/title_background.py` | Carga la portada y anima las olas del mar con una máscara localizada. |

## 4. Reglas de dependencia

```text
main.py
  └── scenes/
        ├── world/ ── entities/ ── systems/
        ├── ui/
        └── systems/

entities/ ── systems/
systems/  ── (stdlib, pygame, data/, assets/)
ui/       ── systems/ (gráficos), entities/ (perfiles), theme
world/    ── entities/, systems/, niveles/
```

- `entities/` no importa `scenes/` ni `ui/`.
- `systems/` no importa `scenes/`.
- `ui/` presenta información; no modifica el estado del mundo.
- `world/` puede usar entidades y sistemas, pero no escenas.
- `scenes/` es la única capa que conoce el flujo de campaña y la sesión.
- `assets/` y `data/` no contienen código ejecutable.
- No hay importaciones circulares.

## 5. Flujo de ejecución

### 5.1 Arranque

```text
main()
  -> pygame.init()
  -> create_window()          # 800 x 450, título BARKBORN
  -> create_scene_manager()   # registra 8 escenas
  -> bucle:
        eventos -> escena activa
        update(dt) -> escena activa
        draw(screen) -> escena activa
        pygame.display.flip()
        clock.tick(60)
  -> pygame.quit()
```

### 5.2 Flujo de escenas

```text
TITLE ── cualquier tecla ──> MAIN_MENU
MAIN_MENU ── JUGAR ─────────> GAME (nivel 0, SELECT)
MAIN_MENU ── NIVELES ───────> LEVEL_SELECT ── ENTER ──> GAME
MAIN_MENU ── PUNTAJES ──────> SCORES
MAIN_MENU ── AYUDA ─────────> HELP
MAIN_MENU ── CRÉDITOS ──────> CREDITS
GAME ── ESC ────────────────> MAIN_MENU
GAME ── derrota/victoria ───> SCORES
```

Todas las transiciones pasan por `SceneManager`, que aplica un fundido y llama a
`on_enter()` de la escena destino.

### 5.3 Flujo de la campaña

```text
GameScene.on_enter()
  -> SESSION.start_level (0..3)
  -> GameWorld(level).reset()
  -> SELECT
  -> elección de compañero
  -> PLAYING
  -> eliminar enemigos (opcional)
  -> tocar portal
  -> LEVEL_COMPLETE
  -> ENTER -> next_level() -> PLAYING (nivel siguiente)
  -> tras el nivel 4 -> victoria -> guardar récord -> SCORES
```

## 6. Simulación

### 6.1 Actualización

`GameWorld.update(dt, intent)`:

1. Ignora la simulación fuera de `PLAYING`/`CLEARED`.
2. Acumula tiempo y actualiza partículas, textos flotantes y plataformas móviles.
3. Divide `dt` en subpasos de como máximo `1/60 s` (hasta 240 subpasos).
4. Ejecuta `_step()` y se detiene si el estado deja de ser jugable.
5. Actualiza la cámara.

`_step()` resuelve, en orden:

1. Movimiento y salto de la jugadora.
2. Disparo y proyectiles.
3. Habilidad del compañero.
4. Actualización del compañero.
5. Enemigos y sus proyectiles.
6. Colisiones de proyectiles.
7. Peligros, contactos, coleccionables, checkpoints, portal y huecos.
8. Limpieza de entidades muertas.
9. Transición a `CLEARED` si no quedan enemigos.

### 6.2 Estados

```text
SELECT -> PLAYING -> CLEARED -> LEVEL_COMPLETE
                  \-> DEAD
```

- `SELECT`: elección de compañero.
- `PLAYING`: simulación activa.
- `CLEARED`: sin enemigos, pero se puede seguir explorando hasta el portal.
- `LEVEL_COMPLETE`: meta alcanzada.
- `DEAD`: salud agotada.

### 6.3 Física

`systems/physics.move_body()` mueve el cuerpo por ejes. La dirección de cada eje
se captura **antes** de resolver las colisiones, de modo que anular la velocidad
dentro del bucle no invierte el lado de corrección de los sólidos restantes.

En el eje X, además, solo se resuelve una pared si el cuerpo ya se solapaba
verticalmente con el sólido **antes** del desplazamiento y cruza su borde desde
fuera. Sin esta comprobación, aterrizar sobre el borde de una plataforma mientras
se avanza empujaba al cuerpo hasta el extremo opuesto del sólido (teletransporte
y caídas falsas). La corrección se validó con el caso de un cuerpo que cae en
`x=950` sobre el borde de una plataforma: antes terminaba en `x=874`; ahora
conserva `x≈954` y aterriza en `bottom=388`.

### 6.4 Salto

`entities/player.py` incorpora dos márgenes de tolerancia:

- **Buffer de entrada (0.14 s):** una pulsación de salto se conserva brevemente,
  de modo que pulsar justo antes de aterrizar inicia el salto al tocar el suelo.
- **Tiempo coyote (0.10 s):** todavía se puede saltar poco después de abandonar
  una cornisa.

El salto se activa con `ESPACIO`, `W` o `↑`. Esto garantiza que el salto funcione
aunque se pulse a la vez que una tecla de movimiento.

### 6.5 Reglas de combate

| Regla | Implementación |
| --- | --- |
| Daño por proyectil | `Player.take_damage(1)`; ignora si hay invulnerabilidad. |
| Escudo de Luna | Absorbe un golpe y otorga 0.6 s de gracia. |
| Distracción de Apolo | `Enemy.distract(4.0)`; detiene el movimiento. |
| Puntaje por enemigo | `Enemy.score_value` (50/90/120/300). |
| Bonus de nivel | 250 si el portal se toca sin enemigos. |
| Caída al vacío | −1 corazón y reaparición en el checkpoint. |

## 7. Datos y persistencia

### 7.1 Niveles

- Ubicación: `niveles/level_0*.json`.
- Formato: JSON con id, nombre, subtítulo, bioma, dimensiones, spawns, portal,
  paleta, plataformas, cajas, puentes, peligros, checkpoints, coleccionables y
  enemigos.
- Validación: `level_loader.normalize_level()` completa campos, limita valores y
  rechaza tipos desconocidos.
- Fallback: si falta un archivo o el JSON es inválido, se usa `DEFAULT_LEVEL` en
  memoria.

### 7.2 Récords

- Ubicación: `data/scores.json`.
- Estructura: `{"records": [{score, time_seconds, level_reached, companion,
  outcome, date}, ...]}`.
- Orden: puntaje descendente y, en empate, menor tiempo.
- Límite: 10 registros.
- Escritura: archivo temporal + `Path.replace()` para evitar corrupción.
- Lectura: tolerante a archivos ausentes, JSON inválido o registros incompletos.

### 7.3 Sesión

`SESSION` (en `scenes/scene.py`) comparte entre escenas:

- `start_level`: nivel elegido en el menú o selector.
- `last_score`, `last_time`, `last_outcome`: resumen de la última partida para el
  Salón de la Fama.

## 8. Renderizado

### 8.1 Orden del mundo

1. Fondo ilustrado del nivel (o respaldo procedural por capas).
2. Plataformas, portal y checkpoints.
3. Coleccionables.
4. Enemigos y proyectiles enemigos.
5. Compañero.
6. Dahiana.
7. Proyectiles de Dahiana.
8. Partículas.
9. Primer plano procedural (solo si no hay fondo ilustrado).
10. Textos flotantes.

El HUD se dibuja después del mundo, y los overlays de pausa/derrota/victoria al
final.

### 8.2 Rendimiento

- El fondo ilustrado se carga y escala una sola vez por nivel (caché por ruta,
  ancho y alto).
- Las capas de respaldo se construyen una vez por nivel.
- Los textos del HUD se cachean por valor (puntaje, tiempo, enemigos,
  enfriamiento y banner).
- Los fondos de menús, miniaturas y retratos se cargan y escalan una sola vez
  mediante `ui/assets.py`; los componentes estáticos se pre-renderizan.
- La cámara solo dibuja entidades visibles cuando aplica. `Camera.visible()`
  compara en coordenadas de pantalla (`rect.left - camera.x`), de modo que los
  elementos de la derecha del nivel no desaparecen al avanzar la cámara.
- Las partículas tienen vida limitada y se eliminan al expirar.
- La simulación usa subpasos acotados para evitar bucles infinitos con `dt`
  grandes.

### 8.3 Fondos ilustrados

Cada nivel declara su fondo en la clave `background` del JSON. El cargador
`world/background.py`:

- Resuelve rutas relativas a la raíz del proyecto.
- Escala con proporción uniforme hasta cubrir el ancho exacto del nivel y
  recorta verticalmente anclando el borde inferior.
- Limita la ampliación a `MAX_UPSCALE = 1.35`; por encima de ese factor ajusta a
  la altura y repite en espejo para no deformar la imagen.
- Devuelve `None` ante archivo ausente o error de lectura; el nivel conserva su
  fondo procedural y nunca se cierra.

Los cuatro fondos miden 2496 × 432 px y se escalan entre 1.04× y 1.20× para
cubrir niveles de 2600–3000 px de ancho. `LevelBackground` organiza el dibujo
como una lista de capas con factor de paralaje. Hoy hay una sola capa con factor
1.0 (la imagen acompaña a la cámara 1:1), por lo que **no se afirma parallax
real**; la estructura queda lista para añadir capas independientes.

### 8.4 Arte procedural

Los personajes, enemigos, plataformas, coleccionables y efectos se dibujan con:

- Rectángulos redondeados, elipses, círculos y polígonos de Pygame.
- Bresenham para líneas, tallos y glifos.
- Punto medio para ojos, flores, monedas y partículas.
- Bézier para cabello, hojas, lianas y tallos.
- Matrices afines para transformar polígonos.

La portada `assets/images/tittle_screen.png` se usa como referencia visual y como
fondo animado del título. El pipeline para sustituir el arte procedural por
spritesheets ilustrados está documentado en `docs/SDD/visual-asset-pipeline.md`.

### 8.5 Interfaces ilustradas — Fase 004B

`ui/assets.py` resuelve los recursos de `assets/images/screens/`, prueba primero el
PNG previsto y después JPG/JPEG/WEBP. `main_menu_bg.png` no existe, por lo que se
integra físicamente `main_menu_bg.jpg` (1376 × 768). El escalado *cover* conserva
la proporción y recorta el sobrante al centro para cubrir 800 × 450. Todas las
pantallas mantienen un respaldo procedural y un aviso no bloqueante.

- `MainMenuScene`: seis botones reales de Pygame con madera, sombras, hover,
  selección y microdesplazamiento; no hay botones añadidos dentro del arte.
- `LevelSelectScene`: cuatro `LevelCard` con las ilustraciones de `stages/`,
  metadatos reales y sin bloqueos inventados.
- `HelpScene`: paneles por categoría con los controles implementados.
- `ScoresScene`: campos reales de `ScoreRecord`, podio y estado vacío.
- `CreditsScene`: contenido previo intacto y mejor composición.
- Selector Apolo/Luna: `apolo_luna.png` a pantalla completa, información de
  habilidad y elección por mitades con ratón, además de los controles anteriores.
- HUD: paneles compactos de cristal, `profile_dahiana.png` con máscara circular,
  nombre DAHIANA, corazones, enemigos, puntaje/tiempo, compañero y cooldown. Se
  eliminó la insignia “AVENTURA SIN LÍMITES”.

El portal tiene un arco de piedra pre-renderizado, energía, arcos y partículas
animadas. `Level.draw_ambient()` añade deriva visual por bioma y el dibujo de
Dahiana/proyectiles añade polvo y estelas. Estos cambios son exclusivamente
visuales: `goal_rect`, física, cámara, cadencias, daño y reglas permanecen intactos.

## 9. Audio

`systems/audio.py`:

- Genera seis efectos WAV en `assets/sounds/` si no existen.
- Usa `pygame.mixer` con 22 050 Hz, mono, 16 bits.
- Si el mezclador no está disponible o el driver es `dummy`, `play()` no hace
  nada y el juego continúa.
- No hay música continua en esta versión. Las fuentes de música libre de
  regalías y los criterios de mezcla se documentan en `docs/MUSICA.md`.

## 10. Pruebas

| Suite | Enfoque |
| --- | --- |
| `tests/test_gameplay.py` | 10 pruebas de la Fase 003: arranque, movimiento, salto, colisiones, disparo, compañeros, habilidades, enfriamiento, ESC y cierre. |
| `tests/test_campaign.py` | 13 pruebas: JSON, persistencia, campaña, selector, derrota/victoria, Bresenham, punto medio, Bézier, transformaciones y regresión de física. |
| `tests/test_backgrounds.py` | 8 pruebas: carga de los cuatro fondos, respaldo procedural, orden de dibujo, visibilidad de cámara, aterrizaje en bordes y salto con W/↑. |
| `tests/test_interfaces.py` | 9 pruebas: fondos de pantalla, caché, fallbacks, retrato circular, teclado/ratón, tarjetas, regreso, estado vacío, selector Apolo/Luna y VFX. |

```bash
$env:SDL_VIDEODRIVER="dummy"
$env:SDL_AUDIODRIVER="dummy"
py -3.13 -m unittest discover -s tests -v
```

Resultado: **40 pruebas OK**.

## 11. Herramientas

| Herramienta | Función |
| --- | --- |
| `tools/capture_screenshots.py` | Genera las 17 capturas de `docs/screenshots/` con SDL `dummy`. |
| `tools/build_gdd_docx.py` | Convierte `docs/GDD.md` en `docs/GDD_BARKBORN.docx` con imágenes, tablas y estilos, usando solo la biblioteca estándar. |

## 12. Decisiones y estado

Las decisiones vigentes están en `docs/SDD/decisions.md`:

- Física propia con `pygame.Rect` (ADR-012 sustituye a ADR-003).
- Niveles en JSON (ADR-013).
- Arte procedural con pipeline futuro (ADR-014).
- Persistencia de puntajes en JSON (ADR-015).
- Pruebas con `unittest` (ADR-016).
- Dependencia final solo de Pygame (ADR-017 sustituye a ADR-009).
- Fondos ilustrados con respaldo procedural y arquitectura por capas (ADR-018).
- Corrección de salto, colisiones de borde y visibilidad de cámara (ADR-019).
- Interfaces ilustradas, componentes, recursos de pantalla y dinamismo visual (ADR-020).

El proyecto está **completo para la entrega**: campaña jugable, menús ilustrados,
datos, persistencia, fondos oficiales, selector Apolo/Luna, HUD compacto, portal y
ambientación animada, audio, 40 pruebas, 17 capturas y documentación.
