# Arquitectura — Estructura del proyecto

## 1. Alcance

Este documento registra la estructura de BARKBORN y la responsabilidad prevista
de cada directorio. Actualmente existe el arranque mínimo de Pygame
(`src/main.py`, Spec 001 — Game Window); el resto de módulos se añadirá mediante
especificaciones SDD. Todavía no existe código de gameplay.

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
│   └── 001-game-window/
│       ├── spec.md
│       ├── plan.md
│       └── tasks.md
├── src/
│   ├── main.py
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
| `src/` | Código fuente del juego; `main.py` es el punto de entrada actual. |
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
arquitectura cuando se implemente el código de gameplay.

## 5. Flujo de ejecución

### 5.1 Arranque implementado (Spec 001)

```text
main() -> pygame.init() -> create_window() -> run_game()
       -> eventos -> fondo -> flip() -> tick(60) -> pygame.quit()
```

`src/main.py` crea una ventana estándar de 800 × 450 con título `BARKBORN`,
mantiene el bucle hasta recibir `pygame.QUIT`, pinta un fondo liso, actualiza la
pantalla y libera Pygame en `finally`. No se cargan recursos ni se procesa
gameplay.

### 5.2 Configuración de ejecución

| Parámetro | Valor |
| --- | --- |
| Punto de entrada | `src/main.py` |
| Resolución inicial | 800 × 450 píxeles |
| Frecuencia objetivo | 60 FPS |
| Modo de ventana | Ventana estándar |

Estos valores están implementados en `src/main.py` y documentados por la
especificación `001-game-window`. La integración con Pymunk y las escenas se
harán en etapas posteriores, guiadas por especificaciones.

### 5.3 Flujo de gameplay previsto (no implementado)

```text
Bucle principal -> Escena activa -> Actualización de sistemas -> Renderizado
```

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
- Marco de pruebas (candidato: `pytest`, aún no declarado).
- Formatos de recursos y de datos.
- Estrategia de empaquetado y distribución.

## 8. Estado actual

La estructura está creada y el arranque mínimo está implementado. Existen
`src/main.py` y `specs/001-game-window/` con `spec.md`, `plan.md` y `tasks.md`;
la Spec 001 está cerrada como **Implementada**, con la prueba real de fallo de
display (T-014) pendiente.

Los directorios que aún no tienen contenido propio (`src/entities/`,
`src/scenes/`, `src/systems/`, `src/ui/`, `assets/`, `assets/*`, `data/` y
`tests/`) conservan su `.gitkeep`. No hay código de gameplay, escenas, físicas
ni combate.
