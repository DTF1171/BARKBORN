# BARKBORN

**BARKBORN** es un videojuego 2D de acción lateral (*run and gun*) con estética
cartoon. La protagonista es **Dahiana**, una exploradora colombiana que
recorre cuatro biomas del país acompañada por **Apolo** o **Luna**, sus dos
perros. El objetivo es restaurar los santuarios de los gigantes y completar la
campaña.

Proyecto final de **IS623 — Computación Gráfica** (Universidad Tecnológica de
Pereira), implementado en **Python 3.13 + Pygame 2.6.1** con rasterización,
curvas de Bézier y transformaciones 2D propias.

![Pantalla de título de BARKBORN](docs/screenshots/01_titulo.png)

## Características

- Campaña completa de **cuatro niveles**: Costa Pacífica, Selva Amazónica,
  Páramo Andino y Desierto de La Tatacoa.
- Cuatro biomas con **fondos ilustrados propios**, paleta, vegetación y
  arquitectura diferenciadas. El fondo acompaña a la cámara y, si falta la
  imagen, el nivel conserva su fondo procedural de respaldo.
- Combate *run and gun*: movimiento, salto de precisión, bláster ancestral y
  cuatro tipos de enemigo (acechador, guardián, escupidor y coloso).
- Dos compañeros jugables con habilidades distintas:
  - **Apolo — Rastreo:** distrae a todos los enemigos durante 4 s.
  - **Luna — Bloqueo:** escudo de 6 s que absorbe el próximo impacto.
  - Enfriamiento compartido de 12 s.
- HUD limpio y compacto con el retrato real de Dahiana, corazones, compañero,
  habilidad/cooldown, enemigos, puntaje, tiempo y recordatorios de control.
- Interfaces ilustradas con los fondos oficiales, botones de madera, paneles,
  tarjetas e iconos reutilizables; navegación por teclado **y ratón**.
- Selector Apolo/Luna con `apolo_luna.png` y retrato HUD desde
  `profile_dahiana.png`.
- Menú principal, selector de nivel, ayuda, créditos y **Salón de las Leyendas**.
- **Puntajes persistentes** en `data/scores.json` (máximo 10 récords, ordenados
  por puntaje y tiempo).
- Niveles definidos en **JSON** (`niveles/level_0*.json`) con validación y
  valores por defecto.
- Personajes, plataformas y efectos **procedurales** dibujados con Pygame y
  algoritmos propios; fondos ilustrados y audio sintetizado a WAV.
- Portal ancestral animado, partículas ambientales por bioma, estelas de disparo
  y polvo de carrera para reforzar la acción sin alterar las reglas jugables.
- **40 pruebas automatizadas** y 17 capturas de evidencia reproducibles.
- Salto con **buffer de entrada y tiempo coyote**, y colisiones de borde
  corregidas para evitar caídas o teletransportes al caminar.

## Capturas

| Pantalla | Vista |
| --- | --- |
| Menú principal | ![](docs/screenshots/02_menu_principal.png) |
| Selección de nivel | ![](docs/screenshots/03_seleccion_nivel.png) |
| Selección de compañero | ![](docs/screenshots/07_seleccion_companero.png) |
| Costa Pacífica | ![](docs/screenshots/08_gameplay_pacifico.png) |
| Selva Amazónica | ![](docs/screenshots/13_gameplay_amazonas.png) |
| Páramo Andino | ![](docs/screenshots/14_gameplay_paramo.png) |
| Desierto de La Tatacoa | ![](docs/screenshots/15_gameplay_tatacoa.png) |

Las 17 capturas están en [`docs/screenshots/`](docs/screenshots/) y se
regeneran con `py -3.13 tools/capture_screenshots.py`.

## Controles

| Acción | Tecla |
| --- | --- |
| Mover a Dahiana | `A` / `D` o `←` / `→` |
| Saltar | `ESPACIO`, `W` o `↑` |
| Disparar | `J` (mantener para fuego continuo) |
| Habilidad del compañero | `E` |
| Pausa | `P` |
| Reiniciar nivel | `R` |
| Volver al menú | `ESC` |
| Navegar menús | `↑` / `↓` o `W` / `S`; también señalar con el ratón |
| Confirmar | `ENTER` o `ESPACIO`; también clic izquierdo |
| Elegir nivel directo | `1` a `4` en el selector |

## Requisitos e instalación

- **Python 3.13.17** (recomendado; el proyecto usa características modernas de
  tipado).
- **Pygame 2.6.1**.
- Windows, Linux o macOS con SDL2 disponible.
- No requiere conexión a internet ni recursos externos.

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / macOS
# source .venv/bin/activate

pip install -r requirements.txt
```

`requirements.txt` fija `pygame==2.6.1`. La física se implementa con
`pygame.Rect` y un resolvedor propio por ejes (ver ADR-012), por lo que Pymunk
no es necesario.

## Ejecución

```bash
python src/main.py
```

También se puede usar el intérprete explícito en Windows:

```bash
py -3.13 src/main.py
```

La ventana se abre a **800 × 450 px** con el título `BARKBORN`. La primera
ejecución crea los efectos de sonido en `assets/sounds/` si no existen.

### Ejecución sin ventana (headless)

Útil para pruebas y capturas:

```powershell
$env:SDL_VIDEODRIVER="dummy"
$env:SDL_AUDIODRIVER="dummy"
python src/main.py
```

## Pruebas

```powershell
$env:SDL_VIDEODRIVER="dummy"
$env:SDL_AUDIODRIVER="dummy"
py -3.13 -m unittest discover -s tests -v
```

Resultado esperado: **40 pruebas OK**.

| Suite | Cobertura |
| --- | --- |
| `tests/test_gameplay.py` | Arranque, movimiento, salto, colisiones, disparo, compañeros, habilidades, enfriamiento, ESC y cierre. |
| `tests/test_campaign.py` | Niveles JSON, persistencia, campaña, selector, derrota/victoria, rasterización y regresión de física. |
| `tests/test_backgrounds.py` | Carga de los cuatro fondos, respaldo procedural, orden de dibujo, visibilidad de cámara, aterrizaje en bordes y salto con `W`/`↑`. |
| `tests/test_interfaces.py` | Fondos de escenas, caché, fallbacks, retrato, ratón, tarjetas, regreso, estado vacío, selector Apolo/Luna y VFX. |

## Estructura del proyecto

```text
BARKBORN/
├── assets/
│   ├── images/
│   │   ├── stages/        # fondos ilustrados de los cuatro niveles
│   │   ├── screens/       # fondos oficiales de las escenas y selector Apolo/Luna
│   │   └── ...            # portada maestra y profile_dahiana.png
│   └── sounds/            # efectos WAV generados
├── data/
│   └── scores.json        # récords persistentes
├── docs/
│   ├── GDD.md             # documento de diseño
│   ├── GDD_BARKBORN.docx  # versión Word generada
│   ├── DEMO_VIDEO.md      # guion del video
│   ├── MUSICA.md          # música libre de regalías
│   ├── CHECKLIST_ENTREGA.md
│   ├── screenshots/       # 17 capturas de evidencia
│   └── SDD/               # arquitectura, ADR y pipeline visual
├── niveles/
│   ├── level_01_pacifico.json
│   ├── level_02_amazonas.json
│   ├── level_03_paramo.json
│   └── level_04_tatacoa.json
├── specs/                 # especificaciones SDD
├── src/
│   ├── main.py
│   ├── entities/          # Player, Companion, Enemy, Projectile
│   ├── scenes/            # título, menú, niveles, juego, ayuda, créditos, puntajes
│   ├── systems/           # física, cámara, gráficos, audio, partículas, puntajes
│   ├── ui/                # assets, componentes, tema, texto, HUD y portada
│   └── world/             # GameWorld, Level, cargador JSON y fondos
├── tests/
├── tools/
│   ├── capture_screenshots.py
│   └── build_gdd_docx.py
├── README.md
└── requirements.txt
```

## Algoritmos gráficos propios

`src/systems/graphics.py` implementa manualmente, y usa en el arte final:

- **Línea de Bresenham** (`bresenham_line_points`, `draw_bresenham_line`).
- **Circunferencia del punto medio** (`midpoint_circle_points`,
  `draw_midpoint_circle`).
- **Curvas de Bézier cuadráticas y cúbicas** (`quadratic_bezier`,
  `cubic_bezier`, `draw_bezier_curve`).
- **Transformaciones afines 2D** (`transform_polygon_2d`): traslación, rotación
  y escalado con matrices.

Se emplean en el cabello de Dahiana, las hojas de las palmeras, los frailejones,
las lianas, las partículas y varios detalles de la interfaz.

## Documentación

- [`docs/GDD.md`](docs/GDD.md) — Documento de Diseño de Juego completo (17
  secciones).
- [`docs/GDD_BARKBORN.docx`](docs/GDD_BARKBORN.docx) — GDD en Word.
- [`docs/DEMO_VIDEO.md`](docs/DEMO_VIDEO.md) — guion de grabación del video.
- [`docs/CHECKLIST_ENTREGA.md`](docs/CHECKLIST_ENTREGA.md) — checklist final de
  entrega y correspondencia con la rúbrica.
- [`docs/FASE_004B_ENTREGA.md`](docs/FASE_004B_ENTREGA.md) — informe de la fase visual.
- [`docs/SDD/architecture.md`](docs/SDD/architecture.md) — arquitectura y
  responsabilidades de cada módulo.
- [`docs/SDD/decisions.md`](docs/SDD/decisions.md) — registro de decisiones
  (ADR).
- [`docs/SDD/requirements.md`](docs/SDD/requirements.md) — enfoque SDD.
- [`docs/SDD/visual-asset-pipeline.md`](docs/SDD/visual-asset-pipeline.md) —
  biblia visual y pipeline de recursos.
- [`docs/MUSICA.md`](docs/MUSICA.md) — opciones de música libre de regalías
  para la banda sonora.
- [`specs/004b-visual-interface-redesign/spec.md`](specs/004b-visual-interface-redesign/spec.md) — rediseño visual de interfaces.
- [`specs/001-game-window/spec.md`](specs/001-game-window/spec.md) — Spec 001.

### Regenerar el GDD en Word

```bash
py -3.13 tools/build_gdd_docx.py
```

El script usa solo la biblioteca estándar (`zipfile`) y produce
`docs/GDD_BARKBORN.docx` con las 17 capturas incrustadas.

## Estado del proyecto

- [x] Estructura modular, `/assets`, `/niveles`, `/data` y `/src`.
- [x] Campaña de cuatro biomas con progresión y victoria final.
- [x] Combate, compañeros, coleccionables y puntos de control.
- [x] Menús, ayuda, créditos, selector de nivel y Salón de la Fama.
- [x] Puntajes persistentes en JSON.
- [x] HUD limpio, selector ilustrado Apolo/Luna y componentes reutilizables.
- [x] Fondos ilustrados integrados en los cuatro niveles, con respaldo
  procedural y arquitectura lista para capas/paralaje futuro.
- [x] Rasterización, Bézier y transformaciones 2D propias.
- [x] 40 pruebas automatizadas y 17 capturas de evidencia.
- [x] GDD en Markdown y DOCX.
- [x] Guion del video demostrativo.

## Créditos

- **Diseño y programación:** Daniel Alberto Trujillo Franco y equipo BARKBORN.
- **Motor:** Python 3.13.17 y Pygame 2.6.1.
- **Curso:** IS623 — Computación Gráfica, Universidad Tecnológica de Pereira.
- **Agradecimientos:** CRIE y a las personas que acompañaron el desarrollo.

Dahiana, Apolo y Luna te esperan en la próxima aventura.
