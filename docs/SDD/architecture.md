# Arquitectura — Estructura inicial del proyecto

## 1. Alcance

Este documento registra la estructura inicial de BARKBORN y la responsabilidad
prevista de cada directorio. En esta etapa **no existe código de juego**: las
carpetas de `src/` solo contienen `.gitkeep` y los módulos se añadirán mediante
especificaciones SDD.

## 2. Árbol del proyecto

```text
BARKBORN/
├── docs/
│   ├── GDD.md
│   └── SDD/
│       ├── requirements.md
│       ├── architecture.md
│       └── decisions.md
├── specs/
├── src/
│   ├── entities/
│   ├── scenes/
│   ├── systems/
│   └── ui/
├── assets/
│   ├── images/
│   ├── sounds/
│   └── fonts/
├── data/
├── tests/
├── README.md
├── requirements.txt
└── .gitignore
```

Los directorios que todavía no tienen contenido propio incluyen un archivo
`.gitkeep` para que Git conserve la carpeta (ver ADR-010). El árbol no repite
ese marcador en cada rama.

## 3. Responsabilidad de cada directorio

| Ruta | Responsabilidad prevista |
| --- | --- |
| `docs/` | Documentación del proyecto: diseño del juego y proceso de desarrollo. |
| `docs/SDD/` | Documentos del proceso SDD: requisitos, arquitectura y decisiones. |
| `specs/` | Una carpeta por funcionalidad especificada antes de implementarla. |
| `src/` | Código fuente del juego y, en el futuro, su punto de entrada. |
| `src/entities/` | Objetos del mundo: protagonista, enemigos, proyectiles y elementos interactivos. |
| `src/scenes/` | Escenas y estados del juego: menús, niveles y transiciones. |
| `src/systems/` | Lógica transversal: entrada, física, colisiones, cámara, audio y guardado. |
| `src/ui/` | Interfaz de usuario: HUD, menús y superposiciones. |
| `assets/` | Recursos binarios del juego, versionables y no generados en tiempo de ejecución. |
| `assets/images/` | Sprites, fondos, tiles y demás imágenes. |
| `assets/sounds/` | Efectos de sonido y música. |
| `assets/fonts/` | Tipografías utilizadas por la interfaz. |
| `data/` | Datos configurables y legibles: niveles, parámetros, textos y ajustes. |
| `tests/` | Pruebas automatizadas del proyecto. |

## 4. Reglas de dependencia previstas

- `scenes/` puede usar `entities/`, `systems/` y `ui/`.
- `entities/` puede usar `systems/`, pero no `scenes/` ni `ui/`.
- `systems/` puede leer de `data/` y `assets/`, pero no depender de `scenes/`.
- `ui/` presenta información y no modifica el estado de gameplay directamente.
- No se permiten importaciones circulares entre paquetes.
- `assets/` y `data/` no contienen código ejecutable.
- `tests/` debe usar las interfaces públicas de `src/`, no detalles internos.

Estas reglas son una guía inicial y podrán refinarse mediante una decisión de
arquitectura cuando exista código real.

## 5. Flujo previsto (no implementado)

```text
Bucle principal -> Escena activa -> Actualización de sistemas -> Renderizado
```

El bucle, la ventana de Pygame y la integración con Pymunk se implementarán en
etapas posteriores, guiados por especificaciones.

## 6. Convenciones de nombres

- Módulos y paquetes: `snake_case`.
- Clases: `PascalCase`.
- Funciones y variables: `snake_case`.
- Constantes: `UPPER_SNAKE_CASE`.
- Recursos: minúsculas, palabras separadas por guion bajo y sin espacios.
- Carpetas de especificación: `NNN-nombre-funcionalidad`.

## 7. Decisiones pendientes

- Política de actualización de dependencias (las versiones actuales están
  fijadas en ADR-008 y ADR-009).
- Resolución y modo de ventana.
- Punto de entrada del juego.
- Marco de pruebas (candidato: `pytest`, aún no declarado).
- Formatos de recursos y de datos.
- Estrategia de empaquetado y distribución.

## 8. Estado actual

La estructura está creada. Los directorios que aún no tienen contenido propio
(`specs/`, `src/`, `src/*`, `assets/`, `assets/*`, `data/` y `tests/`) contienen
únicamente un `.gitkeep`. No hay archivos `.py`, código de gameplay, ventana de
Pygame, físicas ni combate.
