# Registro de Decisiones de Arquitectura (ADR)

Este documento registra las decisiones tecnológicas iniciales de BARKBORN.
Cada decisión incluye contexto, decisión y consecuencias. Las decisiones
aceptadas no se reescriben: si cambian, se añade una nueva entrada que
sustituya a la anterior.

| ID | Decisión | Estado | Fecha |
| --- | --- | --- | --- |
| ADR-001 | Usar Python como lenguaje principal | Aceptada | 2026-12-01 |
| ADR-002 | Usar Pygame como motor de juego | Aceptada | 2026-12-01 |
| ADR-003 | Usar Pymunk para física y colisiones | Sustituida por ADR-012 | 2026-12-01 |
| ADR-004 | Adoptar Spec-Driven Development | Aceptada | 2026-12-01 |
| ADR-005 | Adoptar la estructura de directorios inicial | Aceptada | 2026-12-01 |
| ADR-006 | Separar `assets/` de `data/` | Aceptada | 2026-12-01 |
| ADR-007 | Usar Git para control de versiones | Aceptada | 2026-12-01 |
| ADR-008 | Fijar Python 3.13.17 | Aceptada | 2026-12-01 |
| ADR-009 | Fijar Pygame 2.6.1, Pymunk 7.4.0 y cffi 2.1.1 | Sustituida por ADR-017 | 2026-12-01 |
| ADR-010 | Conservar directorios vacíos con `.gitkeep` | Aceptada | 2026-12-01 |
| ADR-011 | Registrar la inicialización del repositorio Git | Aceptada | 2026-12-01 |
| ADR-012 | Usar física propia con `pygame.Rect` | Aceptada | 2026-12-02 |
| ADR-013 | Definir los niveles en JSON | Aceptada | 2026-12-02 |
| ADR-014 | Generar el arte de forma procedural | Aceptada | 2026-12-02 |
| ADR-015 | Persistir los puntajes en JSON | Aceptada | 2026-12-02 |
| ADR-016 | Usar `unittest` de la biblioteca estándar | Aceptada | 2026-12-02 |
| ADR-017 | Fijar solo Pygame como dependencia final | Aceptada | 2026-12-02 |
| ADR-018 | Integrar fondos ilustrados con respaldo procedural | Aceptada | 2026-12-02 |
| ADR-019 | Corregir salto, colisiones de borde y visibilidad de cámara | Aceptada | 2026-12-02 |
| ADR-020 | Unificar interfaces ilustradas y añadir dinamismo visual | Aceptada | 2026-12-02 |

---

## ADR-001 — Python como lenguaje principal

**Contexto:** el proyecto es un videojuego 2D universitario que debe ser
desarrollable y mantenible por un equipo pequeño.

**Decisión:** implementar BARKBORN en Python.

**Alternativas consideradas:** C++, C# y JavaScript/TypeScript.

**Consecuencias:**

- Positivas: sintaxis accesible, buen ecosistema para prototipos y amplia
  disponibilidad de documentación.
- Negativas: menor rendimiento que lenguajes compilados y necesidad de
  distribuir el intérprete o empaquetar la aplicación.

## ADR-002 — Pygame como motor de juego

**Contexto:** se necesita una biblioteca 2D multiplataforma, de código abierto y
adecuada para un proyecto académico.

**Decisión:** usar Pygame para la ventana, el bucle de juego, la entrada y el
renderizado.

**Alternativas consideradas:** Godot, Unity, Arcade y Pygame-CE.

**Consecuencias:**

- Positivas: control directo del bucle y de la arquitectura, comunidad amplia y
  simplicidad conceptual.
- Negativas: el motor no aporta herramientas de editor, escenas ni física; esos
  elementos deben construirse o integrarse manualmente.

## ADR-003 — Pymunk para física y colisiones

**Contexto:** el juego requiere física 2D y detección de colisiones, y Pygame no
las incluye de forma nativa.

**Decisión:** usar Pymunk como biblioteca de física y colisiones.

**Alternativas consideradas:** física propia y enlaces a Box2D.

**Consecuencias:**

- Positivas: motor de cuerpos rígidos probado, con formas, restricciones y
  callbacks de colisión.
- Negativas: nueva dependencia, necesidad de sincronizar los cuerpos físicos
  con los sprites y de definir una capa de abstracción para no acoplar el
  gameplay a Pymunk.

## ADR-004 — Adoptar Spec-Driven Development

**Contexto:** el proyecto debe planificarse y evaluarse de forma trazable, y
todavía no existe código de gameplay.

**Decisión:** toda funcionalidad se especifica en `specs/` antes de
implementarse, siguiendo el flujo descrito en
`docs/SDD/requirements.md`.

**Alternativas consideradas:** desarrollo guiado solo por el GDD y desarrollo
directo sin especificaciones.

**Consecuencias:**

- Positivas: alcance explícito, criterios de aceptación verificables y mejor
  trazabilidad entre diseño, código y pruebas.
- Negativas: mayor esfuerzo de documentación y necesidad de mantener las
  especificaciones actualizadas.

## ADR-005 — Estructura de directorios inicial

**Contexto:** se necesita una organización escalable que separe documentación,
especificaciones, código, recursos, datos y pruebas.

**Decisión:** crear `docs/`, `specs/`, `src/` con los subdirectorios
`entities/`, `scenes/`, `systems/` y `ui/`, además de `assets/` con `images/`,
`sounds/` y `fonts/`, `data/` y `tests/`.

**Alternativas consideradas:** una carpeta única para todo el código y una
estructura por capas generada por un framework.

**Consecuencias:**

- Positivas: responsabilidades claras, crecimiento ordenado y fácil ubicación de
  cada artefacto.
- Negativas: la estructura debe mantenerse disciplinadamente y las carpetas
  vacías no se versionan en Git sin un archivo marcador.

## ADR-006 — Separar `assets/` de `data/`

**Contexto:** el proyecto combinará recursos binarios con datos de
configuración y contenido.

**Decisión:** almacenar imágenes, sonidos y fuentes en `assets/`, y datos
legibles o configurables en `data/`.

**Alternativas consideradas:** una sola carpeta de recursos.

**Consecuencias:**

- Positivas: distinción entre contenido binario y datos editables, y posibilidad
  de tratar ambos tipos de archivo de forma distinta.
- Negativas: requiere criterio al decidir dónde ubicar cada nuevo archivo.

## ADR-007 — Git para control de versiones

**Contexto:** el proyecto universitario requiere historial de cambios y trabajo
colaborativo.

**Decisión:** usar Git como sistema de control de versiones, con un
`.gitignore` que excluya caché, entornos virtuales, archivos de IDE y
artefactos locales.

**Consecuencias:**

- Positivas: historial, ramas y revisión de cambios.
- Negativas: en esta etapa no se ha inicializado el repositorio ni se han
  realizado commits; ambas acciones se harán cuando el equipo lo decida.

> **Actualización:** el repositorio fue inicializado posteriormente; ver
> ADR-011.

## ADR-008 — Fijar Python 3.13.17

**Contexto:** el proyecto necesita una versión de Python con ruedas binarias de
Pygame y Pymunk para Windows, macOS y Linux, sin obligar al equipo a compilar
extensiones en C.

**Decisión:** fijar **Python 3.13.17** como versión recomendada y documentada.

**Verificación realizada el 2026-12-01:**

- Pygame 2.6.1 se publicó el 2024-09-29 como *Python 3.13 bugfix release* y
  distribuye ruedas `cp313` para Windows (`win32`, `win_amd64`), macOS
  (`x86_64`, `arm64`) y Linux (`manylinux`).
- Pymunk 7.4.0 requiere Python >= 3.9, declara clasificadores para 3.9–3.15 y
  distribuye ruedas `cp313` para Windows, macOS y Linux.
- Python 3.13.17 ofrece instaladores oficiales para Windows (`amd64`, `arm64`
  y `x86`); 3.13.18 no ofrece instaladores `.exe` en el listado consultado.
- Python 3.14.10 no es viable con Pygame 2.6.1: no existen ruedas `cp314`.

**Alternativas consideradas:**

- Python 3.12.10: compatible, pero más antigua y sin ventajas para este
  proyecto.
- Python 3.13.18: sin instalador Windows verificado; exigiría compilar.
- Python 3.14.10: sin ruedas de Pygame 2.6.1 para `cp314`.

**Consecuencias:**

- Positivas: instalación binaria en las tres plataformas principales, sin
  compilar Pygame ni Pymunk; soporte explícito de Python 3.13 por ambas
  bibliotecas.
- Negativas: la rama 3.13 está en fase de correcciones de seguridad desde
  octubre de 2026; habrá que actualizar dentro de la rama y planificar la
  migración a Python 3.14 cuando Pygame publique ruedas compatibles.

## ADR-009 — Fijar Pygame 2.6.1, Pymunk 7.4.0 y cffi 2.1.1

**Contexto:** un archivo de dependencias con rangos abiertos permite que una
instalación futura cambie el comportamiento del proyecto sin revisión. Pymunk
además requiere `cffi` en Python anterior a 3.14.

**Decisión:** fijar en `requirements.txt` las versiones
`pygame==2.6.1`, `pymunk==7.4.0` y `cffi==2.1.1`.

**Verificación realizada el 2026-12-01:**

- Pygame 2.6.1 es la última versión publicada y no declara dependencias.
- Pymunk 7.4.0 es la última versión publicada y declara
  `cffi>=1.17.1` cuando la versión de Python es menor que 3.14.
- cffi 2.1.1 es la última versión publicada, requiere Python >= 3.10, ofrece
  ruedas `cp313` y satisface el requisito de Pymunk.

**Alternativas consideradas:**

- Mantener rangos como `pygame>=2.6`: rechazado por falta de reproducibilidad.
- Fijar versiones anteriores: sin beneficio y con menos soporte de Python 3.13.
- No fijar `cffi`: `pip` resolvería una versión cambiante; se prefiere fijarla
  porque BARKBORN es una aplicación y no una biblioteca.

**Consecuencias:**

- Positivas: entorno reproducible y combinación de versiones verificada.
- Negativas: las actualizaciones son manuales; `cffi` se fija aunque sea una
  dependencia transitiva, por lo que debe revisarse si Pymunk cambia su
  requisito.

## ADR-010 — Conservar directorios vacíos con `.gitkeep`

**Contexto:** Git no versiona directorios vacíos, y la estructura inicial
contiene carpetas que deben conservarse hasta que reciban contenido real.

**Decisión:** añadir un archivo `.gitkeep` vacío a cada directorio sin contenido
propio: `specs/`, `src/`, `src/entities/`, `src/scenes/`, `src/systems/`,
`src/ui/`, `assets/`, `assets/images/`, `assets/sounds/`, `assets/fonts/`,
`data/` y `tests/`.

**Alternativas consideradas:**

- No conservar las carpetas y crearlas cuando se necesiten: rechazado porque la
  estructura forma parte de la organización acordada.
- Usar archivos `README.md` en cada carpeta: añade documentación redundante.
- Mantener solo un archivo en la raíz: no permite conservar cada subcarpeta.

**Consecuencias:**

- Positivas: la estructura sobrevive a un clonado del repositorio y los
  directorios quedan visibles desde el primer commit.
- Negativas: se añaden archivos marcadores que no aportan funcionalidad; se
  pueden mantener o retirar cuando la carpeta tenga contenido real.

## ADR-011 — Registrar la inicialización del repositorio Git

**Contexto:** ADR-007 adoptó Git y registró que el repositorio aún no se había
inicializado. Posteriormente se creó el repositorio local en la raíz del
proyecto.

**Decisión:** registrar que el repositorio Git ya está inicializado. Esta
entrada no cambia la decisión de usar Git; actualiza únicamente su estado de
inicialización. No se realizan commits, cambios de rama ni configuración de
remotos en esta etapa.

**Verificación:** el directorio `.git/` existe en la raíz del proyecto
(verificado el 2026-12-01).

**Consecuencias:**

- Positivas: el proyecto dispone de un repositorio local para futuras
  operaciones de control de versiones.
- Negativas: la creación de commits y la configuración de un remoto quedan
  pendientes; no se ejecutan operaciones Git en esta etapa.

---

## ADR-012 — Física propia con `pygame.Rect`

**Contexto:** ADR-003 preveía Pymunk para física y colisiones. Durante la
implementación se comprobó que el gameplay necesita un control determinista,
subpasos estables, pruebas headless y una resolución de colisiones predecible
para plataformas de `pygame.Rect`. Pymunk añadía complejidad de sincronización
entre cuerpos rígidos y sprites sin aportar una ventaja clara para un juego de
plataformas 2D de este alcance.

**Decisión:** implementar la física en `src/systems/physics.py` con gravedad,
velocidad límite y movimiento por ejes. La dirección de cada eje se captura
antes de resolver las colisiones para que anular la velocidad dentro del bucle no
cambie el lado de corrección de los sólidos restantes.

**Alternativas consideradas:** mantener Pymunk con una capa de abstracción;
usar un motor físico externo; resolver colisiones solo con `Rect.colliderect`.

**Consecuencias:**

- Positivas: comportamiento determinista, pruebas estables, cero dependencias
  nativas adicionales y control total del *feel* del salto y el retroceso.
- Negativas: no hay cuerpos rígidos, restricciones ni simulación de rotación; si
  el alcance creciera, habría que ampliar el resolvedor o reconsiderar Pymunk.

**Sustituye a:** ADR-003.

## ADR-013 — Definir los niveles en JSON

**Contexto:** la campaña necesita cuatro escenarios con dimensiones, paletas,
plataformas, enemigos, coleccionables y checkpoints distintos. Incluir estos
datos en el código dificultaría el ajuste y la revisión.

**Decisión:** almacenar cada nivel en `niveles/level_0*.json` y cargarlo con
`src/world/level_loader.py`. El cargador valida tipos, completa valores por
defecto y aplica un nivel de respaldo si el archivo falta o está corrupto.

**Alternativas consideradas:** niveles definidos en Python; un único archivo
JSON para toda la campaña; un editor externo.

**Consecuencias:**

- Positivas: contenido editable sin tocar la lógica, validación centralizada,
  cuatro biomas diferenciados y posibilidad de añadir niveles sin recompilar.
- Negativas: el esquema debe mantenerse documentado y los errores de tipeo se
  detectan solo al cargar.

## ADR-014 — Generar el arte de forma procedural

**Contexto:** la dirección artística aprobada es 2D ilustrado/cartoon, inspirada
en `assets/images/tittle_screen.png`. El entorno de desarrollo no dispone de un
servicio de generación de imágenes y la entrega debe funcionar sin recursos
externos.

**Decisión:** dibujar personajes, enemigos, fondos, plataformas y efectos con
Pygame y con los algoritmos propios de `src/systems/graphics.py` (Bresenham,
punto medio, Bézier y transformaciones afines). La portada maestra se usa como
referencia y como fondo animado del título y el menú. El pipeline para producir
spritesheets ilustrados en el futuro queda documentado en
`docs/SDD/visual-asset-pipeline.md`.

**Alternativas consideradas:** esperar recursos externos; usar imágenes
placeholder; mezclar pixel art.

**Consecuencias:**

- Positivas: el juego es autocontenido, reproducible, sin dependencias de arte
  externo y demuestra los algoritmos de la rúbrica en el arte final.
- Negativas: el acabado es vectorial/procedural y no alcanza el detalle de una
  ilustración pintada; la sustitución por sprites requerirá un cargador de
  hojas de sprites.

## ADR-015 — Persistir los puntajes en JSON

**Contexto:** el proyecto debe conservar récords entre ejecuciones y mostrarlos
en el Salón de la Fama. Una base de datos o un servicio externo sería
desproporcionado para un juego local.

**Decisión:** guardar hasta 10 registros en `data/scores.json`, ordenados por
puntaje descendente y, en empate, por menor tiempo. La escritura usa un archivo
temporal y `Path.replace()` para evitar corrupción. La lectura ignora archivos
ausentes o inválidos.

**Alternativas consideradas:** SQLite; un archivo binario; no persistir.

**Consecuencias:**

- Positivas: formato legible y versionable, fácil de inspeccionar, sin
  dependencias y tolerante a fallos.
- Negativas: no hay concurrencia ni consultas; el archivo puede editarse
  manualmente y el límite de 10 registros es fijo.

## ADR-016 — Usar `unittest` de la biblioteca estándar

**Contexto:** el proyecto necesitaba una suite automatizada que pudiera
ejecutarse sin instalar dependencias adicionales y en modo headless. ADR-016
resuelve la decisión pendiente sobre el marco de pruebas.

**Decisión:** usar `unittest` con `python -m unittest discover -s tests -v`.
Las pruebas configuran `SDL_VIDEODRIVER=dummy` y `SDL_AUDIODRIVER=dummy` antes de
importar Pygame.

**Alternativas consideradas:** `pytest`; pruebas manuales; `doctest`.

**Consecuencias:**

- Positivas: cero dependencias extra, integración directa con Python y 31
  pruebas reproducibles en Windows/Linux/macOS.
- Negativas: `unittest` es más verboso que `pytest` y no tiene *fixtures*
  avanzados; para el tamaño actual es suficiente.

## ADR-017 — Fijar solo Pygame como dependencia final

**Contexto:** ADR-009 fijó Pygame, Pymunk y cffi. Tras ADR-012, el código no
importa Pymunk ni cffi; mantenerlos en `requirements.txt` obligaría a instalar
dependencias no usadas.

**Decisión:** fijar únicamente `pygame==2.6.1` en `requirements.txt`. Python
3.13.17 se mantiene como versión recomendada (ADR-008).

**Alternativas consideradas:** conservar Pymunk por compatibilidad histórica;
abrir el rango de Pygame.

**Consecuencias:**

- Positivas: instalación más simple y rápida, menor superficie de fallos y
  coherencia con el código real.
- Negativas: se pierde la preparación para una futura migración a Pymunk; si se
  retoma, habrá que añadir la dependencia y una nueva decisión.

**Sustituye a:** ADR-009.

---

## ADR-018 — Integrar fondos ilustrados con respaldo procedural

**Contexto:** la dirección artística aprobada es 2D ilustrado/cartoon. ADR-014
resolvió el arte de personajes, enemigos y plataformas de forma procedural, pero
los cuatro escenarios contaban solo con fondos generados por código. Se
incorporaron cuatro ilustraciones de escenario (`assets/images/stages/`), de
2496 × 432 px cada una, y era necesario integrarlas sin deformarlas, sin romper
el rendimiento y sin que una imagen ausente impidiera jugar.

**Decisión:**

- Crear `src/world/background.py` con un cargador cacheado por
  (ruta, ancho, alto), escalado uniforme, recorte inferior y límite de
  ampliación `MAX_UPSCALE = 1.35`.
- Asociar cada nivel a su imagen mediante la clave `background` del JSON, con un
  mapa `LEVEL_BACKGROUNDS` como valor por defecto.
- Dibujar la imagen antes que plataformas, enemigos, personajes y HUD; la imagen
  acompaña a la cámara 1:1.
- Modelar el fondo como una lista de `BackgroundLayer` con factor de paralaje,
  aunque hoy solo exista una capa con factor 1.0.
- Conservar el arte procedural anterior como **fallback** si la imagen falta o
  falla su carga.

**Alternativas consideradas:** estirar la imagen para cubrir el nivel
(deformación); dejar el fondo procedural; exigir imágenes del tamaño exacto de
cada nivel.

**Consecuencias:**

- Positivas: los cuatro biomas tienen identidad visual propia, el escalado se
  mantiene entre 1.04× y 1.20× (sin pérdida visible), el juego nunca se cierra
  por un fondo ausente y la arquitectura admite capas futuras.
- Negativas: la entrega incluye ~7.6 MB de PNG; con una sola capa **no hay
  parallax real**, solo desplazamiento 1:1, y así se documenta.

## ADR-019 — Corregir salto, colisiones de borde y visibilidad de cámara

**Contexto:** durante las pruebas de juego se detectaron tres fallos:

1. Pulsar `ESPACIO` mientras se avanzaba no siempre iniciaba el salto.
2. Dahiana caía o se teletransportaba al caminar sobre el borde de una
   plataforma.
3. Plataformas y enemigos de la derecha del nivel no se dibujaban cuando la
   cámara avanzaba.

**Decisión:**

- **Salto:** aceptar `ESPACIO`, `W` y `↑`, y añadir un buffer de entrada de
  0.14 s y un tiempo coyote de 0.10 s en `entities/player.py`.
- **Colisiones:** en `systems/physics.move_body()`, resolver el eje X solo
  cuando el cuerpo ya se solapaba verticalmente con el sólido antes del
  desplazamiento y cruza su borde desde fuera.
- **Cámara:** comparar en coordenadas de pantalla (`rect.left - camera.x`) en
  `systems/camera.Camera.visible()`.
- Añadir `tests/test_backgrounds.py` con pruebas de regresión para los tres
  casos.

**Alternativas consideradas:** aumentar la tolerancia del salto sin buffer;
reordenar los sólidos; desactivar el recorte de la cámara.

**Consecuencias:**

- Positivas: el salto responde de forma consistente, el personaje deja de caer
  por teletransporte en los bordes y el escenario completo se mantiene visible.
- Negativas: el buffer y el tiempo coyote introducen una tolerancia deliberada
  que debe documentarse para no confundirla con un salto infinito.

---

## ADR-020 — Unificar interfaces ilustradas y añadir dinamismo visual

**Contexto:** las escenas eran funcionales, pero no compartían un sistema visual y
no aprovechaban los fondos oficiales de `assets/images/screens/`. El HUD ocupaba
demasiado espacio, incluía una insignia decorativa permanente y usaba un retrato
procedural. También se solicitó integrar `apolo_luna.png`, `profile_dahiana.png`
y sensación de movimiento cercana a un run-and-gun cartoon sin alterar las reglas
jugables aprobadas.

**Decisión:**

- Centralizar la carga/caché de imágenes en `src/ui/assets.py`, con conversión,
  escalado *cover* proporcional, miniaturas, retratos circulares y fallbacks.
- Reutilizar `Panel`, `Button`, `LevelCard` e iconos de `src/ui/components.py`.
- Integrar los fondos reales en menú, niveles, ayuda, puntajes y créditos. Usar
  `main_menu_bg.jpg` porque `main_menu_bg.png` no está presente; no editar el arte
  para insertar texto o botones y componer alrededor de sus rótulos existentes.
- Incorporar `apolo_luna.png` al selector, manteniendo teclado y añadiendo ratón.
- Sustituir el HUD por paneles compactos translúcidos, usar el retrato real de
  Dahiana y eliminar “AVENTURA SIN LÍMITES”.
- Mejorar portal, proyectiles, carrera y ambientación únicamente en métodos de
  dibujo. `goal_rect`, cámara, física, hitboxes, cadencias, habilidades y reglas de
  progresión no cambian.
- Verificar con `tests/test_interfaces.py` y 17 capturas regenerables.

**Alternativas consideradas:** dibujar cada escena con superficies ad hoc; forzar
la conversión del JPG a un PNG nuevo; duplicar los títulos incluidos en las
imágenes; cambiar velocidades/cadencias para aumentar la dinámica.

**Consecuencias:**

- Positivas: identidad visual coherente, navegación con teclado/ratón, mejor
  legibilidad, menos carga por fotograma y 40 pruebas reproducibles.
- Negativas: los fondos contienen algunos rótulos integrados, así que su composición
  condiciona la ubicación de los paneles. Los personajes siguen usando arte
  procedural hasta la futura producción de spritesheets.

---

## Decisiones pendientes

| Tema | Estado |
| --- | --- |
| Política de actualización de dependencias | Pendiente para futuras versiones. |
| Marco de pruebas | Resuelto por ADR-016 (`unittest`). |
| Formatos de imágenes, audio y fuentes | Resuelto: PNG para portada, WAV sintetizado y fuente por defecto de Pygame. |
| Formato de los datos de niveles y configuración | Resuelto por ADR-013 (JSON). |
| Estrategia de empaquetado y distribución | Pendiente; la entrega se ejecuta con Python y Pygame instalados. |

La resolución y el modo de ventana (800 × 450, ventana estándar) y el punto de
entrada (`src/main.py`) quedaron resueltos por la Spec 001 — Game Window. No se
añade un ADR específico porque la decisión está registrada en la especificación
y en `docs/SDD/architecture.md`.
