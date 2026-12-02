# Especificación 004B — Rediseño visual completo de interfaces

| Campo | Valor |
| --- | --- |
| ID | `004b-visual-interface-redesign` |
| Título | Interfaces ilustradas, navegación por teclado/ratón, selector Apolo/Luna y HUD limpio |
| Estado | **Implementada (IMPLEMENTED)** — verificada con 40 pruebas y 17 capturas |
| Fecha | 2026-12-02 |
| Depende de | `001-game-window`, `002-scene-management`, `003-player-foundation` y Fase 004A |

## 1. Contexto y objetivo

Las escenas funcionaban, pero combinaban fondos procedurales, textos sueltos y tarjetas de distinta jerarquía visual. Esta fase unifica toda la presentación bajo la dirección 2D ilustrada/cartoon de la portada oficial, integra los recursos reales entregados en `assets/images/` y añade más movimiento visual sin modificar las reglas jugables aprobadas.

## 2. Recursos verificados físicamente

| Recurso | Formato y dimensiones reales | Uso |
| --- | --- | --- |
| `assets/images/screens/main_menu_bg.jpg` | JPEG, 1376 × 768 | Menú principal; se acepta JPG porque el PNG indicado no existe. |
| `assets/images/screens/level_select_bg.png` | PNG, 1376 × 768 | Selector de nivel. |
| `assets/images/screens/help_bg.png` | PNG, 1376 × 768 | Ayuda; conserva visible el rótulo ya incluido en el arte. |
| `assets/images/screens/scores_bg.png` | PNG, 1376 × 768 | Puntajes; conserva el título incluido en el arte. |
| `assets/images/screens/credits_bg.png` | PNG, 1376 × 768 | Créditos. |
| `assets/images/screens/apolo_luna.png` | PNG, 2702 × 1536 | Selector de compañero. |
| `assets/images/profile_dahiana.png` | PNG, 209 × 128 | Retrato circular de Dahiana en el HUD. |
| `assets/images/stages/stage_0*/background.png` | PNG, 2496 × 432 cada uno | Fondos de nivel y miniaturas de las tarjetas. |

No se alteran las imágenes para escribir texto o botones dentro de ellas. Los rótulos que ya forman parte de la ilustración se respetan y la interfaz se compone alrededor.

## 3. Alcance

- Fondos ilustrados con escalado *cover*, recorte centrado y caché centralizada.
- Componentes `Panel`, `Button` y `LevelCard`, más iconos de corazón, calavera, moneda, reloj, rayo y huella.
- Menú principal con botones de madera, estados normal/hover/seleccionado, animación y entradas de teclado y ratón.
- Cuatro tarjetas de nivel con nombre, bioma, miniatura, metadatos reales, selección y hover; sin bloqueos o progresos inventados.
- Ayuda en paneles de Movimiento, Salto, Disparo, Habilidades Apolo/Luna y Navegación.
- Tabla de puntajes con los campos persistentes reales, podio visual y estado vacío ilustrado.
- Créditos con composición central y el mismo contenido autorizado.
- Selector Apolo/Luna basado en `apolo_luna.png`, con información de habilidad y selección por teclado y ratón.
- HUD compacto estilo cristal: **DAHIANA**, retrato real, cinco corazones, enemigos, puntaje, tiempo, compañero, habilidad, enfriamiento y recordatorios. Se elimina por completo la insignia “AVENTURA SIN LÍMITES”.
- Portal ancestral animado, partículas ambientales por bioma, polvo/estelas de carrera y proyectiles con estela pulsante.

## 4. Fuera de alcance y restricciones

No se modifican física, colisiones, hitboxes, cámara, movimiento, disparo, enemigos, habilidades, puntajes, enfriamientos, progresión ni condiciones de victoria/derrota. El dinamismo añadido es **visual**. No se inventan niveles bloqueados, estadísticas, herramientas, nombres, mecánicas, spritesheets, parallax real ni dependencias.

## 5. Requisitos funcionales

| ID | Requisito | Verificación |
| --- | --- | --- |
| RF-001 | Las seis pantallas usan su recurso real a 800 × 450 sin deformación. | `test_screen_backgrounds_are_real_scaled_and_cached`; capturas 02–07. |
| RF-002 | La ausencia de imágenes produce un fallback ilustrado sin excepciones. | `test_missing_screen_assets_have_safe_fallbacks`. |
| RF-003 | Menú y selector admiten teclado, hover y clic. | Pruebas de menú y tarjetas en `test_interfaces.py`. |
| RF-004 | Las tarjetas muestran solo metadatos de `level_metadata()`. | Inspección y captura 03. |
| RF-005 | La ayuda documenta únicamente controles implementados. | Revisión cruzada con `GameScene`, `Player` y `Companion`. |
| RF-006 | Puntajes lee `ScoreRecord`; sin registros presenta un estado vacío. | `test_scores_empty_state_is_illustrated_and_safe`. |
| RF-007 | Ayuda, puntajes y créditos pueden regresar al menú con teclado o ratón. | `test_secondary_scenes_return_with_mouse`. |
| RF-008 | El selector usa `apolo_luna.png` y permite escoger a Luna con el ratón. | `test_companion_art_and_mouse_selection`; captura 07. |
| RF-009 | El HUD muestra DAHIANA y `profile_dahiana.png` recortado circularmente. | `test_dahiana_profile_is_loaded_and_circular`; captura 08. |
| RF-010 | Portal, ambientación y acción se dibujan con recursos pre-cacheados. | `test_portal_and_ambient_effects_render`; capturas 16–17. |
| RF-011 | Las diez pruebas de gameplay y toda la suite anterior siguen aprobadas. | 31 pruebas anteriores + 9 nuevas = **40 OK**. |

## 6. Requisitos no funcionales

- Recursos cargados una sola vez por ruta/tamaño y convertidos con `convert()` o `convert_alpha()` cuando proceda.
- Fondos escalados conservando proporción; miniaturas con recorte centrado.
- Superficies y textos estáticos pre-renderizados; contadores cacheados por valor.
- Ninguna dependencia nueva: solo Python/Pygame y biblioteca estándar.
- Escenas separadas de los componentes visuales; el HUD no altera el mundo.
- Navegación coherente y ausencia de glifos no soportados por la fuente por defecto.

## 7. Criterios de aceptación

1. Arranque y flujo título → menú → nivel/compañero → gameplay sin errores.
2. Todas las opciones del menú conservan su comando y todas las escenas secundarias pueden regresar.
3. Las 17 capturas existen y pueden regenerarse con `tools/capture_screenshots.py`.
4. La ausencia de fondos de pantalla no impide dibujar ninguna escena ni escoger compañero.
5. `compileall` no reporta errores y `unittest discover` termina con **40 pruebas OK**, incluidas las 10 de Fase 003.

## 8. Decisiones de presentación

- `main_menu_bg.jpg` es la fuente efectiva del menú al no existir `main_menu_bg.png`.
- Los títulos ya impresos en las ilustraciones no se duplican con títulos grandes.
- La selección del compañero usa los dos rótulos del arte como títulos y añade solamente paneles de habilidad, nivel y acciones.
- Los cambios de ritmo Contra/Cuphead se limitan a feedback visual para no contradecir las restricciones de gameplay.

## 9. Verificación ejecutada

```powershell
py -3.13 -m compileall -q src tests tools
py -3.13 -m unittest discover -s tests -v
py -3.13 tools/capture_screenshots.py
```

Resultado: **40 pruebas OK** y **17 capturas** generadas en `docs/screenshots/`.
