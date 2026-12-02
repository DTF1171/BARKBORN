# Checklist de entrega — BARKBORN

> Proyecto final de **IS623 — Computación Gráfica**.
>
> Fecha de cierre: **2026-12-02**.

## 1. Artefactos obligatorios

| Artefacto | Ruta | Estado |
| --- | --- | --- |
| Código fuente modular | `src/` | Listo |
| Punto de entrada | `src/main.py` | Listo |
| Portada / recursos visuales | `assets/images/tittle_screen.png` | Listo |
| Fondos ilustrados | `assets/images/stages/*/background.png` (4) | Listo |
| Efectos de sonido | `assets/sounds/*.wav` | Generados por el juego |
| Niveles | `niveles/level_01_pacifico.json` … `level_04_tatacoa.json` | Listo |
| Datos persistentes | `data/scores.json` | Listo |
| GDD Markdown | `docs/GDD.md` | Listo |
| GDD Word | `docs/GDD_BARKBORN.docx` | Listo |
| Fondos de escenas y retratos | `assets/images/screens/`, `assets/images/profile_dahiana.png` | Listo |
| Capturas de evidencia | `docs/screenshots/` (17 imágenes) | Listo |
| Guion del video | `docs/DEMO_VIDEO.md` | Listo |
| Música recomendada | `docs/MUSICA.md` | Listo |
| Pruebas | `tests/test_gameplay.py`, `tests/test_campaign.py`, `tests/test_backgrounds.py`, `tests/test_interfaces.py` | 40 OK |
| README | `README.md` | Listo |
| Dependencias | `requirements.txt` (`pygame==2.6.1`) | Listo |

## 2. Comandos de verificación

### 2.1 Instalación

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2.2 Ejecución

```powershell
py -3.13 src/main.py
```

### 2.3 Pruebas

```powershell
$env:SDL_VIDEODRIVER="dummy"
$env:SDL_AUDIODRIVER="dummy"
py -3.13 -m unittest discover -s tests -v
```

Resultado esperado:

```text
Ran 40 tests
OK
```

### 2.4 Capturas

```powershell
py -3.13 tools/capture_screenshots.py
```

### 2.5 GDD en Word

```powershell
py -3.13 tools/build_gdd_docx.py
```

## 3. Correspondencia con la rúbrica

| Requisito del proyecto | Dónde se cumple |
| --- | --- |
| GDD completo | `docs/GDD.md`, `docs/GDD_BARKBORN.docx`. |
| Estructura `/src` modular | `entities/`, `scenes/`, `systems/`, `ui/`, `world/`. |
| Recursos en `/assets` | Portada, fondos ilustrados y efectos WAV. |
| Niveles en `/niveles` | Cuatro JSON validados. |
| Datos en `/data` | `scores.json` con récords. |
| Menús y pantallas | Título, menú, niveles, juego, ayuda, créditos, puntajes. |
| Rasterización manual | `src/systems/graphics.py` (Bresenham, punto medio, Bézier). |
| Transformaciones 2D | `transform_polygon_2d` con matrices. |
| Animación | Cabello, olas, enemigos, partículas, HUD y transiciones. |
| Jugabilidad | Campaña, combate, compañeros, coleccionables, victoria/derrota. |
| Persistencia | `src/systems/score_storage.py` y `data/scores.json`. |
| Evidencia | Capturas, pruebas y video demostrativo. |

## 4. Puntos que debe revisar el evaluador

1. Abrir el juego y completar el nivel 1 con Apolo.
2. Elegir a Luna y comprobar el escudo con `E`.
3. Probar el selector de nivel (`NIVELES`) y empezar en La Tatacoa.
4. Provocar una derrota o completar la campaña para ver el guardado.
5. Entrar a `PUNTAJES` y comprobar el nuevo registro.
6. Revisar `docs/GDD_BARKBORN.docx` y las capturas.
7. Ejecutar las 40 pruebas automatizadas.
8. Ver el video demostrativo según `docs/DEMO_VIDEO.md`.

## 5. Notas técnicas

- La versión entregada no usa Pymunk: la física se implementa con
  `pygame.Rect` y un resolvedor por ejes (ADR-012, ADR-019).
- El salto se activa con `ESPACIO`, `W` o `↑`, con buffer de entrada y tiempo
  coyote (ADR-019).
- Fondos oficiales en todas las escenas y selector Apolo/Luna; navegación con
  teclado y ratón, y HUD limpio con `profile_dahiana.png` (ADR-020).
- Los cuatro niveles usan fondos ilustrados propios; si falta una imagen, el
  nivel conserva su fondo procedural de respaldo (ADR-018).
- Personajes, enemigos, plataformas y efectos siguen siendo procedurales y se
  dibujan con Pygame y algoritmos propios; no es pixel art (ADR-014).
- El audio se sintetiza en WAV y se degrada en silencio si no hay dispositivo.
  Las opciones de música libre de regalías están en `docs/MUSICA.md`.
- Los récords se guardan con reemplazo atómico para evitar corrupción.
- Los niveles tienen un nivel de respaldo si un JSON falta o está corrupto.

## 6. Firma de cierre

| Campo | Valor |
| --- | --- |
| Proyecto | BARKBORN |
| Curso | IS623 — Computación Gráfica |
| Institución | Universidad Tecnológica de Pereira |
| Equipo | Daniel Alberto Trujillo Franco y equipo BARKBORN |
| Estado | Completo para entrega |
| Fecha | 2026-12-02 |
