# BARKBORN

BARKBORN es un videojuego 2D de acción lateral (*run and gun*) inspirado en
clásicos arcade como *Contra*. La protagonista es **Dahiana**, una exploradora
que recorre diferentes biomas de Colombia y descubre la historia de unos
antiguos gigantes.

## Tecnologías utilizadas

- **Python 3.13.17** — lenguaje principal del proyecto.
- **Pygame 2.6.1** — motor de juego (ventana, bucle, entrada y renderizado).
- **Pymunk 7.4.0** — física y colisiones 2D.
- **cffi 2.1.1** — dependencia transitiva requerida por Pymunk.
- **Git** — control de versiones.

## Requisitos para ejecutar el proyecto

> El proyecto ya incluye el arranque mínimo de Pygame en `src/main.py`
> (Spec 001 — Game Window); esta sección describe lo necesario para preparar el
> entorno y ejecutarlo.

- **Python 3.13.17** (versión recomendada; ver compatibilidad abajo).
- `pip` y, preferiblemente, un entorno virtual.
- Dependencias fijadas en `requirements.txt`:
  - `pygame==2.6.1`
  - `pymunk==7.4.0`
  - `cffi==2.1.1` (dependencia transitiva de Pymunk)

### Versiones y compatibilidad verificada

| Componente | Versión | Verificación |
| --- | --- | --- |
| Python | 3.13.17 | Instaladores oficiales para Windows; es la rama más reciente con ruedas de Pygame 2.6.1. Soporte de seguridad hasta octubre de 2029. |
| Pygame | 2.6.1 | Última versión estable; publicada como *Python 3.13 bugfix release* y con ruedas `cp313` para Windows, macOS y Linux. |
| Pymunk | 7.4.0 | Última versión estable; requiere Python >= 3.9, declara soporte hasta 3.15 y ofrece ruedas `cp313`. |
| cffi | 2.1.1 | Requiere Python >= 3.10, ofrece ruedas `cp313` y satisface el requisito `cffi>=1.17.1` de Pymunk. |

> Verificado contra los metadatos de PyPI y python.org el 2026-12-01. No se
> instalaron paquetes.

Se descarta Python 3.14.x porque Pygame 2.6.1 no publica ruedas `cp314`. Se
elige 3.13.17 frente a 3.13.18 porque esta última no ofrece instalador oficial
para Windows en la verificación realizada.

Preparación del entorno (referencia; las dependencias no se instalan
automáticamente):

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Ejecución del arranque actual:

```bash
python src/main.py
```

La ventana debe abrirse a 800 × 450 píxeles con el título `BARKBORN`, mostrar
un fondo liso y cerrarse con el botón X. Las versiones exactas de Python y
Pygame usadas en la prueba manual no quedaron registradas; la configuración
objetivo es la fijada en `requirements.txt`.

## Estado actual del desarrollo

**Estado actual — Etapa 0 completada y arranque mínimo de Pygame implementado
(Spec 001).**

- [x] Estructura de directorios.
- [x] Documentación base (GDD y SDD).
- [x] Versiones de Python y dependencias fijadas y documentadas.
- [x] Directorios vacíos conservados en Git mediante `.gitkeep`.
- [x] Ventana de Pygame y bucle principal (Spec 001 — Game Window).
- [ ] Prueba real de fallo de display de la Spec 001 (T-014).
- [ ] Código de gameplay.
- [ ] Física, colisiones y combate.
- [ ] Personajes, niveles y recursos definitivos.

El repositorio Git ya fue inicializado. Esta etapa no incluye la creación de
commits.

## Documentación

- [`docs/GDD.md`](docs/GDD.md) — estructura del documento de diseño del juego.
- [`docs/SDD/requirements.md`](docs/SDD/requirements.md) — propósito del
  desarrollo basado en especificaciones.
- [`docs/SDD/architecture.md`](docs/SDD/architecture.md) — estructura y
  responsabilidad de cada directorio.
- [`docs/SDD/decisions.md`](docs/SDD/decisions.md) — registro de decisiones
  tecnológicas.
- [`specs/001-game-window/spec.md`](specs/001-game-window/spec.md) — Spec 001:
  ventana principal y ciclo de ejecución (implementada).
