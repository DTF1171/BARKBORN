# Plan técnico — 001-game-window

| Campo | Valor |
| --- | --- |
| Especificación | `001-game-window` |
| Estado | **Implementado** — Spec 001 cerrada el 2026-12-01 |
| Enfoque | Arranque mínimo de Pygame en un único punto de entrada |
| Archivo de código implementado | `src/main.py` |

## 1. Resumen

Se implementará un script ejecutable que inicializa Pygame, crea una ventana de
800 × 450 píxeles, ejecuta un bucle a 60 FPS, atiende el evento de cierre y
libera los recursos en un bloque `finally`. No se introduce ninguna abstracción
de escenas, entidades o sistemas porque el alcance es únicamente el arranque.

## 2. Archivos afectados

| Archivo | Acción | Propósito |
| --- | --- | --- |
| `src/main.py` | Crear | Punto de entrada, ventana, bucle y limpieza. |
| `specs/001-game-window/spec.md` | Creado | Especificación funcional y criterios de aceptación. |
| `specs/001-game-window/plan.md` | Creado | Este plan técnico. |
| `specs/001-game-window/tasks.md` | Creado | Desglose y trazabilidad de tareas. |

No se modificarán `requirements.txt`, `README.md`, `docs/GDD.md`,
`docs/SDD/architecture.md`, `docs/SDD/decisions.md`, `assets/` ni `data/`
durante esta especificación sin autorización expresa.

## 3. Diseño del módulo

### 3.1 Constantes

```python
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 450
WINDOW_SIZE = (WINDOW_WIDTH, WINDOW_HEIGHT)
WINDOW_TITLE = "BARKBORN"
FPS = 60
BACKGROUND_COLOR = (0, 0, 0)
```

Las constantes se declaran en el nivel superior del módulo para evitar valores
mágicos y facilitar su revisión.

### 3.2 Funciones previstas

| Función | Responsabilidad |
| --- | --- |
| `create_window() -> pygame.Surface` | Crear la superficie con `pygame.display.set_mode(WINDOW_SIZE)` y establecer el título. |
| `process_events() -> bool` | Recorrer `pygame.event.get()` y devolver `False` al recibir `pygame.QUIT`. |
| `run_game(screen: pygame.Surface) -> None` | Ejecutar el bucle: eventos, fondo liso, actualización y `clock.tick(FPS)`. |
| `main() -> int` | Orquestar inicialización, ejecución, manejo de errores y limpieza. |

No se crean clases ni gestores de escenas en esta etapa. La extracción a
`src/scenes/` se hará cuando exista una especificación que lo justifique.

### 3.3 Flujo de `main()`

```text
main()
  try:
      pygame.init()
      screen = create_window()
      run_game(screen)
  except pygame.error as error:
      imprimir mensaje en stderr
      return 1
  finally:
      pygame.quit()
  return 0
```

El punto de entrada del módulo será:

```python
if __name__ == "__main__":
    raise SystemExit(main())
```

`SystemExit` propaga el código devuelto por `main()` y permite que el bloque
`finally` se ejecute antes de terminar.

### 3.4 Bucle principal

```text
run_game(screen)
  clock = pygame.time.Clock()
  running = True
  while running:
      running = process_events()
      screen.fill(BACKGROUND_COLOR)
      pygame.display.flip()
      clock.tick(FPS)
```

- Los eventos se procesan antes de dibujar.
- `fill()` y `flip()` mantienen la ventana visible y receptiva, sin recursos
  externos.
- `tick(FPS)` se ejecuta exactamente una vez por iteración y al final del
  ciclo, por lo que limita la tasa de fotogramas.
- No se usa `pygame.time.delay()` ni esperas activas.

### 3.5 Manejo de eventos

- Se procesan todos los eventos disponibles en cada iteración con
  `pygame.event.get()`.
- Solo `pygame.QUIT` cambia el estado del bucle a `False`.
- No se implementan atajos de teclado ni otras acciones.

### 3.6 Limpieza y errores

- `pygame.init()` se ejecuta dentro del bloque protegido.
- Un fallo de inicialización o de `set_mode()` se captura como `pygame.error`.
- Se imprime un mensaje claro en `sys.stderr` y se devuelve 1.
- `pygame.quit()` se ejecuta en `finally`, incluso si la inicialización o el
  bucle fallan.
- `KeyboardInterrupt` no se captura; el `finally` garantiza la limpieza y la
  interrupción se propaga.

## 4. Coherencia con la arquitectura

| Regla de `docs/SDD/architecture.md` | Cumplimiento |
| --- | --- |
| `src/` contiene el código fuente y su punto de entrada. | `src/main.py` es el punto de entrada. |
| `scenes/` gestiona escenas y estados. | No se crean escenas porque solo existe un estado de arranque. Se documenta como solución temporal. |
| `systems/` contiene lógica transversal. | No se introduce lógica transversal; el control de entrada y reloj es mínimo y vive en el punto de entrada. |
| `entities/` y `ui/` no deben usarse todavía. | No se crean ni se importan. |
| `assets/` y `data/` no contienen código. | No se modifican ni se cargan. |
| No se permiten importaciones circulares. | Solo se importa la biblioteca estándar y `pygame`. |
| Versiones fijadas en ADR-008/009. | Se usa Python 3.13.17 y Pygame 2.6.1. |
| Pymunk se integra en una etapa posterior. | No se importa `pymunk`. |

**Decisión de diseño:** el bucle permanece en `src/main.py` durante esta
especificación. Cuando se especifiquen escenas y estados, el bucle y el manejo
de escenas podrán trasladarse a `src/scenes/` sin cambiar el contrato externo
del punto de entrada. Esto evita una abstracción prematura y respeta el alcance
acotado de SDD.

## 5. Estrategia de verificación

### 5.1 Verificación estática

```bash
python -m py_compile src/main.py
```

Debe finalizar sin errores. También se revisará que no existan imports de
`pymunk` ni de módulos de gameplay.

### 5.2 Verificación manual

1. Ejecutar `python src/main.py` desde la raíz del proyecto.
2. Comprobar que la ventana mide 800 × 450 píxeles y se titula `BARKBORN`.
3. Comprobar que la ventana permanece activa y responde.
4. Cerrar la ventana con el botón de cierre.
5. Comprobar que el proceso termina sin traza de error y con código 0.

En PowerShell, el código de salida se puede comprobar con `$LASTEXITCODE`
después de ejecutar el script.

### 5.3 Verificación de FPS

- Revisar que existe un único `pygame.time.Clock()` y que `tick(60)` se llama
  una vez por iteración.
- Opcionalmente, instrumentar temporalmente `clock.get_fps()` o contar
  iteraciones durante dos segundos; la instrumentación no forma parte de la
  entrega.

### 5.4 Verificación de errores

- Forzar un fallo de display, por ejemplo con un `SDL_VIDEODRIVER` inválido, y
  comprobar que el programa muestra un mensaje y devuelve un código distinto de
  cero.
- Comprobar que no queda una ventana abierta ni un proceso huérfano.

### 5.5 Verificación de alcance

- Confirmar que no se cargan archivos de `assets/`.
- Confirmar que no existen imports de `pymunk`.
- Confirmar que no se implementan personajes, movimiento, física ni combate.

No se agregará un marco de pruebas automatizado en esta especificación porque
la decisión sobre `pytest` sigue pendiente en la arquitectura. La verificación
es estática y manual.

## 6. Riesgos y mitigaciones

| Riesgo | Impacto | Mitigación |
| --- | --- | --- |
| Pygame no está instalado en el entorno de ejecución. | No se puede validar la ventana. | Instalar las dependencias fijadas en el entorno del equipo antes de la verificación; no se instala automáticamente. |
| Entorno sin display (CI o servidor). | `set_mode()` falla. | Verificar en un escritorio; probar la ruta de error con un driver inválido. |
| El hardware no alcanza 60 FPS. | La tasa real es menor. | 60 es el objetivo y el límite de `tick()`; documentar la medición. |
| Advertencias de audio de `pygame.init()`. | Ruido en la salida, no fallo. | No se usa audio; la ventana debe funcionar aunque el audio no esté disponible. |
| El bucle crece y invade responsabilidades de escenas. | Deuda arquitectónica. | Mantener el alcance mínimo y extraer escenas en una especificación posterior. |

## 7. Secuencia de implementación

1. Crear `src/main.py` con constantes y estructura de funciones.
2. Implementar la creación de ventana.
3. Implementar el procesamiento de eventos y el bucle.
4. Implementar la inicialización, el manejo de errores y la limpieza.
5. Ejecutar la verificación estática y manual.
6. Actualizar el estado de la especificación solo después de que el
   responsable la apruebe y de que se completen las verificaciones.
