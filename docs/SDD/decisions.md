# Registro de Decisiones de Arquitectura (ADR)

Este documento registra las decisiones tecnológicas iniciales de BARKBORN.
Cada decisión incluye contexto, decisión y consecuencias. Las decisiones
aceptadas no se reescriben: si cambian, se añade una nueva entrada que
sustituya a la anterior.

| ID | Decisión | Estado | Fecha |
| --- | --- | --- | --- |
| ADR-001 | Usar Python como lenguaje principal | Aceptada | 2026-12-01 |
| ADR-002 | Usar Pygame como motor de juego | Aceptada | 2026-12-01 |
| ADR-003 | Usar Pymunk para física y colisiones | Aceptada | 2026-12-01 |
| ADR-004 | Adoptar Spec-Driven Development | Aceptada | 2026-12-01 |
| ADR-005 | Adoptar la estructura de directorios inicial | Aceptada | 2026-12-01 |
| ADR-006 | Separar `assets/` de `data/` | Aceptada | 2026-12-01 |
| ADR-007 | Usar Git para control de versiones | Aceptada | 2026-12-01 |
| ADR-008 | Fijar Python 3.13.17 | Aceptada | 2026-12-01 |
| ADR-009 | Fijar Pygame 2.6.1, Pymunk 7.4.0 y cffi 2.1.1 | Aceptada | 2026-12-01 |
| ADR-010 | Conservar directorios vacíos con `.gitkeep` | Aceptada | 2026-12-01 |
| ADR-011 | Registrar la inicialización del repositorio Git | Aceptada | 2026-12-01 |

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

## Decisiones pendientes

| Tema | Estado |
| --- | --- |
| Política de actualización de dependencias | Pendiente |
| Marco de pruebas (candidato: `pytest`) | Pendiente |
| Formatos de imágenes, audio y fuentes | Pendiente |
| Formato de los datos de niveles y configuración | Pendiente |
| Estrategia de empaquetado y distribución | Pendiente |

La resolución y el modo de ventana (800 × 450, ventana estándar) y el punto de
entrada (`src/main.py`) quedaron resueltos por la Spec 001 — Game Window. No se
añade un ADR específico porque la decisión está registrada en la especificación
y en `docs/SDD/architecture.md`.
