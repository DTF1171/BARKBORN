# Requisitos del Desarrollo Basado en Especificaciones (SDD)

## 1. Propósito

BARKBORN se desarrollará mediante **Spec-Driven Development (SDD)**: antes de
implementar una funcionalidad, esta se describe, se revisa y se aprueba en una
especificación. La especificación es la fuente de verdad del comportamiento
esperado y el código se escribe para cumplirla.

Este documento define cómo se aplica SDD en el proyecto. No describe
funcionalidades del juego; esas se documentan en `specs/`.

## 2. Qué significa SDD en BARKBORN

- Toda funcionalidad nueva comienza con una especificación en `specs/`.
- La especificación define el problema, el alcance, los requisitos y los
  criterios de aceptación **antes** de escribir código.
- La implementación solo se considera terminada cuando satisface los criterios
  de aceptación y las pruebas correspondientes.
- Si durante la implementación aparece una necesidad no prevista, primero se
  actualiza la especificación y luego el código.
- Las decisiones técnicas relevantes se registran en `docs/SDD/decisions.md`.

## 3. Principios

1. **Especificar antes de implementar.** Ninguna mecánica, sistema o escena se
   desarrolla sin una especificación asociada.
2. **Requisitos verificables.** Cada requisito debe poder comprobarse mediante
   una prueba, una revisión manual o un criterio observable.
3. **Trazabilidad.** Debe poder relacionarse cada requisito con su
   implementación y sus pruebas.
4. **Cambios explícitos.** Los cambios de alcance se documentan; no se
   introducen de forma silenciosa.
5. **Documentación viva.** Las especificaciones se mantienen actualizadas
   mientras la funcionalidad exista.
6. **Alcance acotado.** Cada especificación cubre una funcionalidad pequeña y
   entregable.

## 4. Flujo de trabajo

1. **Idea o necesidad.** Se identifica una funcionalidad o un problema.
2. **Especificación.** Se crea la carpeta de la especificación en `specs/` y se
   redacta `spec.md`.
3. **Requisitos y aceptación.** Se definen requisitos funcionales, no
   funcionales y criterios de aceptación.
4. **Diseño técnico.** Si la funcionalidad lo requiere, se redacta `plan.md`
   con el enfoque de implementación.
5. **Tareas.** Se desglosa el trabajo en `tasks.md`.
6. **Aprobación.** La especificación se revisa y se marca como aprobada.
7. **Implementación.** Se escribe el código y las pruebas.
8. **Verificación.** Se comprueban los criterios de aceptación y las pruebas.
9. **Cierre.** La especificación se actualiza con el resultado y, si aplica, se
   registra una decisión de arquitectura.

## 5. Convención propuesta para las especificaciones

```text
specs/
└── NNN-nombre-funcionalidad/
    ├── spec.md    # problema, alcance, requisitos y aceptación
    ├── plan.md    # diseño técnico (opcional)
    └── tasks.md   # desglose de tareas (opcional)
```

- `NNN` es un número secuencial de tres dígitos (`001`, `002`, ...).
- `nombre-funcionalidad` se escribe en `kebab-case`.
- Estados posibles de una especificación: **Borrador**, **Aprobada**,
  **Implementada**, **Obsoleta**.

## 6. Contenido mínimo de una especificación

- Contexto y problema.
- Objetivo.
- Alcance y fuera de alcance.
- Requisitos funcionales (RF).
- Requisitos no funcionales (RNF).
- Criterios de aceptación.
- Casos límite y errores esperados.
- Dependencias con otras especificaciones.
- Preguntas abiertas.

## 7. Relación con otros documentos

| Documento | Responsabilidad |
| --- | --- |
| `docs/GDD.md` | Qué es el juego y cómo se concibe. |
| `docs/SDD/requirements.md` | Cómo se especifica y se verifica el trabajo. |
| `docs/SDD/architecture.md` | Dónde vive cada responsabilidad en el código. |
| `docs/SDD/decisions.md` | Por qué se tomaron las decisiones técnicas. |
| `specs/` | Qué se va a implementar, requisito por requisito. |

## 8. Estado actual

- Spec 001 — Game Window: implementada y verificada.
- Spec 002 — Scene Management: escenas y transiciones integradas en el juego.
- Spec 003 — Player Foundation: gameplay, compañeros y diez pruebas aprobadas.
- Fase 004A — Pipeline visual: documentado; cuatro fondos de nivel integrados.
- Spec 004B — Visual Interface Redesign: implementada con 40 pruebas totales y 17
  capturas, fondos de escena, componentes reutilizables, selector Apolo/Luna,
  HUD limpio y efectos visuales.
- Las especificaciones y tareas vigentes se encuentran en `specs/`; el resultado
  detallado de esta fase está en `docs/FASE_004B_ENTREGA.md`.
