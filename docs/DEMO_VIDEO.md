# Guion del video demostrativo — BARKBORN

> **Duración objetivo:** 4 minutos 30 segundos.
>
> **Formato:** 1280 × 720 o 1920 × 1080, 30 o 60 FPS, audio de micrófono.
>
> **Objetivo:** demostrar que BARKBORN cumple los requisitos del proyecto final
> de IS623: juego completo, menús, campaña, datos persistentes, algoritmos
> gráficos propios y evidencia visual.

## 1. Preparación antes de grabar

### 1.1 Entorno

```powershell
# Desde la raíz del proyecto
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Comprobar que el juego abre:

```powershell
py -3.13 src/main.py
```

### 1.2 Estado limpio

Para una demostración reproducible:

1. Cerrar el juego.
2. Hacer una copia de seguridad de `data/scores.json` si se quiere conservar.
3. Dejar el archivo con los dos récords de ejemplo incluidos en el repositorio.
4. Borrar `assets/sounds/*.wav` si se quiere mostrar la generación automática de
   audio en la primera ejecución.

### 1.3 Grabación

- Usar OBS Studio o la grabadora de pantalla del sistema.
- Capturar la ventana de Pygame a 800 × 450 y escalarla a 1280 × 720.
- Grabar el micrófono en una pista separada.
- Silenciar notificaciones del sistema.
- Comprobar que el volumen del juego sea audible pero no sature.

### 1.4 Tomas de respaldo

Las capturas de `docs/screenshots/` sirven como respaldo si alguna toma en vivo
falla. Se regeneran con:

```powershell
py -3.13 tools/capture_screenshots.py
```

## 2. Estructura general

| Bloque | Tiempo | Contenido |
| --- | --- | --- |
| 1. Apertura | 0:00–0:20 | Título, nombre del proyecto y objetivo. |
| 2. Menús | 0:20–0:50 | Menú principal, ayuda, créditos, puntajes y selector. |
| 3. Inicio de partida | 0:50–1:20 | Selección de compañero y nivel 1. |
| 4. Combate y habilidad | 1:20–2:10 | Movimiento, salto, disparo, Apolo y coleccionables. |
| 5. Campaña | 2:10–3:10 | Recorrido por los cuatro biomas y un coloso. |
| 6. Estados | 3:10–3:50 | Pausa, derrota, nivel completado y victoria. |
| 7. Cierre técnico | 3:50–4:30 | Puntajes, estructura del código y despedida. |

## 3. Guion detallado

### Bloque 1 — Apertura (0:00–0:20)

**Imagen:** pantalla de título (`01_titulo.png`), con las olas animadas.

**Narración sugerida:**

> “BARKBORN es un videojuego 2D de acción lateral con estética cartoon,
> desarrollado en Python y Pygame para el curso IS623 de Computación Gráfica. La
> protagonista es Dahiana, una exploradora que recorre cuatro biomas de Colombia
> junto a sus perros Apolo y Luna.”

**Acciones:**

1. Mostrar el título durante 5 segundos.
2. Pulsar cualquier tecla para entrar al menú.
3. Hacer una pausa breve para que se lea el menú.

**Puntos a resaltar:**

- Portada ilustrada.
- Título `BARKBORN`.
- Botones ilustrados y navegación por teclado o ratón.

### Bloque 2 — Menús (0:20–0:50)

**Imagen:** menú principal (`02_menu_principal.png`).

**Narración:**

> “El menú principal da acceso a la aventura, al selector de nivel, al Salón de
> las Leyendas, a la ayuda y a los créditos. Se puede navegar con teclado o ratón.”

**Acciones:**

1. Bajar hasta **AYUDA** y abrirla; mostrar controles y compañeros durante 5 s.
2. Volver con ESC.
3. Abrir **PUNTAJES**; mostrar la tabla y la fecha de los récords.
4. Volver con ESC.
5. Abrir **NIVELES**; recorrer las cuatro tarjetas con las flechas.
6. Detenerse en **Costa Pacífica** y pulsar ENTER.

**Puntos a resaltar:**

- Menú completo.
- Ayuda con controles.
- Persistencia visible en el Salón de la Fama.
- Selector de nivel con los cuatro biomas.

### Bloque 3 — Inicio de partida (0:50–1:20)

**Imagen:** selección de compañero (`07_seleccion_companero.png`).

**Narración:**

> “Antes de empezar se elige compañero. Apolo distrae a los enemigos; Luna crea
> un escudo. La habilidad tiene doce segundos de enfriamiento y cambia el ritmo
> del combate.”

**Acciones:**

1. Mostrar las dos tarjetas y sus descripciones.
2. Elegir **APOLO** con ENTER.
3. Avanzar por la costa durante 5 segundos.
4. Saltar un par de veces y disparar contra el primer acechador.

**Puntos a resaltar:**

- Tarjetas de compañero.
- HUD: retrato, corazones, tarjeta, calavera, moneda, tiempo e insignia.
- Movimiento y salto.

### Bloque 4 — Combate y habilidad (1:20–2:10)

**Imagen:** gameplay de Costa Pacífica (`08_gameplay_pacifico.png`).

**Narración:**

> “El combate combina desplazamiento, salto y disparo. Los enemigos patrullan y
> los escupidores atacan a distancia. Al recoger monedas, botiquines y
> relámpagos, el puntaje y la cadencia cambian.”

**Acciones:**

1. Disparar a un acechador hasta derrotarlo; mostrar el `+50` flotante.
2. Recoger una moneda; mostrar el incremento de puntaje.
3. Acercarse a un grupo y pulsar **E** para usar **RASTREO** de Apolo.
4. Mostrar el signo de exclamación y los enemigos detenidos.
5. Recoger un relámpago y disparar en ráfaga.
6. Abrir la pausa con **P** durante 2 segundos y continuar.

**Puntos a resaltar:**

- Feedback de impacto y partículas.
- Habilidad de Apolo.
- Coleccionables.
- Pausa.

### Bloque 5 — Campaña (2:10–3:10)

**Narración:**

> “La campaña recorre cuatro biomas: Costa Pacífica, Selva Amazónica, Páramo
> Andino y Desierto de La Tatacoa. Cada uno tiene su propio fondo ilustrado,
> paleta, vegetación, arquitectura y enemigos.”

**Acciones:**

1. Llegar al portal del nivel 1; mostrar **NIVEL COMPLETADO**.
2. Pulsar ENTER y mostrar el inicio del nivel 2.
3. Avanzar por la selva; mostrar un escupidor y un coloso.
4. Repetir una toma corta del páramo y del desierto.
5. En el desierto, mostrar a Dahiana frente a un coloso y disparar.

**Puntos a resaltar:**

- Transición entre niveles.
- Cuatro fondos ilustrados visualmente distintos.
- Coloso con barra de vida.
- Conservación de salud y puntaje.

> **Nota de grabación:** si se quiere llegar rápido a cada bioma, usar el selector
> de nivel (`NIVELES`) en lugar de completar los cuatro niveles en vivo. El video
> puede alternar tomas del selector con tomas de gameplay.

### Bloque 6 — Estados (3:10–3:50)

**Narración:**

> “El juego contempla pausa, derrota, nivel completado y victoria de campaña. Al
> terminar o al perder, el puntaje se guarda en el Salón de la Fama.”

**Acciones:**

1. Mostrar **PAUSA** (`09_pausa.png`) durante 2 s.
2. Provocar una derrota o cargar la captura `11_derrota.png`.
3. Mostrar **NIVEL COMPLETADO** (`10_nivel_completado.png`).
4. Mostrar **CAMPAÑA COMPLETADA** (`12_campana_completada.png`).
5. Abrir **PUNTAJES** y señalar el nuevo registro.

**Puntos a resaltar:**

- Overlays legibles.
- Guardado de récords.
- Reinicio con R.

### Bloque 7 — Cierre técnico (3:50–4:30)

**Imagen:** estructura del proyecto y `src/systems/graphics.py`.

**Narración:**

> “El proyecto está organizado en módulos: entidades, escenas, sistemas, interfaz
> y mundo. Los niveles se cargan desde JSON y los récords se guardan en
> `data/scores.json`. La rasterización es propia: Bresenham, circunferencia del
> punto medio, curvas de Bézier y transformaciones afines. Los personajes,
> enemigos y plataformas se dibujan de forma procedural, y cada nivel usa un
> fondo ilustrado propio con respaldo procedural. Las treinta y una pruebas
> automatizadas pasan en modo headless.”

**Acciones:**

1. Mostrar brevemente el árbol de carpetas.
2. Abrir `src/systems/graphics.py` y señalar las funciones principales.
3. Mostrar la terminal con:

   ```powershell
   $env:SDL_VIDEODRIVER="dummy"
   $env:SDL_AUDIODRIVER="dummy"
   py -3.13 -m unittest discover -s tests -v
   ```

4. Mostrar el resultado **40 pruebas OK**.
5. Volver al juego o a la portada y despedirse.

**Puntos a resaltar:**

- Modularidad.
- Niveles JSON.
- Persistencia.
- Algoritmos propios.
- Pruebas.

## 4. Texto de cierre

> “BARKBORN es una aventura completa, modular y reproducible. Dahiana, Apolo y
> Luna están listos para una nueva expedición. Gracias por acompañarnos.”

## 5. Tomas mínimas de respaldo

| Toma | Archivo |
| --- | --- |
| Título | `docs/screenshots/01_titulo.png` |
| Menú | `docs/screenshots/02_menu_principal.png` |
| Selector | `docs/screenshots/03_seleccion_nivel.png` |
| Puntajes | `docs/screenshots/04_puntajes.png` |
| Ayuda | `docs/screenshots/05_ayuda.png` |
| Créditos | `docs/screenshots/06_creditos.png` |
| Compañero | `docs/screenshots/07_seleccion_companero.png` |
| Costa | `docs/screenshots/08_gameplay_pacifico.png` |
| Pausa | `docs/screenshots/09_pausa.png` |
| Nivel completado | `docs/screenshots/10_nivel_completado.png` |
| Derrota | `docs/screenshots/11_derrota.png` |
| Campaña | `docs/screenshots/12_campana_completada.png` |
| Selva | `docs/screenshots/13_gameplay_amazonas.png` |
| Páramo | `docs/screenshots/14_gameplay_paramo.png` |
| Tatacoa | `docs/screenshots/15_gameplay_tatacoa.png` |
| Portal | `docs/screenshots/16_portal_animado.png` |
| Acción | `docs/screenshots/17_accion_run_gun.png` |

## 6. Checklist de grabación

- [ ] El juego abre sin errores.
- [ ] El audio del juego se escucha.
- [ ] La ventana está a 800 × 450 y se escala sin deformarse.
- [ ] El micrófono no satura.
- [ ] No hay notificaciones del sistema.
- [ ] Se muestran los cuatro biomas.
- [ ] Se muestra la habilidad de Apolo o Luna.
- [ ] Se muestra la pausa y al menos un overlay de fin.
- [ ] Se muestra el Salón de la Fama.
- [ ] Se muestra la terminal con las 40 pruebas OK.
- [ ] La duración final está entre 4 y 5 minutos.
- [ ] El video se exporta en MP4 (H.264) y se sube a la plataforma indicada.

## 7. Créditos del video

- **Juego:** BARKBORN.
- **Equipo:** Daniel Alberto Trujillo Franco y equipo BARKBORN.
- **Curso:** IS623 — Computación Gráfica.
- **Institución:** Universidad Tecnológica de Pereira.
- **Música:** sin música continua; efectos sintetizados por el juego. Las
  opciones de música libre de regalías están documentadas en `docs/MUSICA.md`.
