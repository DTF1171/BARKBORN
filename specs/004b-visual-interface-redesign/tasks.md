# Tareas — Especificación 004B

| ID | Tarea | Resultado | Estado |
| --- | --- | --- | --- |
| T-001 | Auditar estructura, escenas, HUD, persistencia, pipeline y formatos reales. | Inventario físico de fondos, miniaturas y retratos completado. | [x] |
| T-002 | Centralizar carga, caché, conversión y escalado de imágenes. | `src/ui/assets.py`: caché por ruta/tamaño, *cover scale* y fallback. | [x] |
| T-003 | Crear componentes reutilizables e iconos. | `src/ui/components.py`: `Panel`, `Button`, `LevelCard` e iconos cacheados. | [x] |
| T-004 | Rediseñar menú principal. | Fondo oficial, panel ilustrado, seis botones de madera, teclado/ratón y animación. | [x] |
| T-005 | Rediseñar selector de nivel. | Cuatro tarjetas con fondos reales, metadatos y selección/hover. | [x] |
| T-006 | Reorganizar ayuda por categorías reales. | Cinco paneles y botón VOLVER. | [x] |
| T-007 | Mejorar puntajes sin inventar datos. | Tabla persistente, podio y estado vacío. | [x] |
| T-008 | Mejorar créditos conservando su contenido. | Panel central, jerarquía y navegación por teclado/ratón. | [x] |
| T-009 | Integrar selector ilustrado Apolo/Luna. | `apolo_luna.png`, paneles de habilidad y selección con clic. | [x] |
| T-010 | Rediseñar HUD compacto y limpio. | `profile_dahiana.png`, DAHIANA, paneles de cristal y controles; insignia retirada. | [x] |
| T-011 | Mejorar portales y dinamismo visual. | Arco ancestral, energía/partículas animadas, ambientación, estelas y polvo. | [x] |
| T-012 | Añadir validación de UI y recursos faltantes. | `tests/test_interfaces.py`: 9 pruebas nuevas; suite total 40 OK. | [x] |
| T-013 | Regenerar evidencia visual. | 17 capturas, incluidas portal y acción run-and-gun. | [x] |
| T-014 | Actualizar SDD, GDD y README. | ADR-020, arquitectura, pipeline, especificación, tareas y documentación de usuario. | [x] |
| T-015 | Preparar entrega en Git. | Remoto `origin` verificado; commit y push solicitados por el usuario. | [x] |

## Evidencia principal

- Menú: `docs/screenshots/02_menu_principal.png`.
- Niveles: `docs/screenshots/03_seleccion_nivel.png`.
- Puntajes: `docs/screenshots/04_puntajes.png`.
- Ayuda: `docs/screenshots/05_ayuda.png`.
- Créditos: `docs/screenshots/06_creditos.png`.
- Apolo/Luna: `docs/screenshots/07_seleccion_companero.png`.
- HUD: `docs/screenshots/08_gameplay_pacifico.png`.
- Portal: `docs/screenshots/16_portal_animado.png`.
- Acción: `docs/screenshots/17_accion_run_gun.png`.

## Pendientes para una fase posterior

- Sprite sheets ilustrados de personajes y enemigos, siguiendo la Fase 004A.
- Música continua, parallax con capas independientes y gamepad.
- Cambios de dificultad, jefes o nuevas mecánicas: requieren una especificación y autorización separadas porque no forman parte de esta fase visual.
