# Pipeline de Producción e Integración Visual — Fase 004A (Dirección Artística Oficial)

| Campo | Valor |
| --- | --- |
| Documento | `docs/SDD/visual-asset-pipeline.md` |
| Fase SDD | **Fase 004A — Preparación del Pipeline Visual · actualización Fase 004B** |
| Dirección Artística Aprobada | **Opción A — 2D Ilustrado / Cartoon Comercial** |
| Referencia Maestra | `assets/images/tittle_screen.png` (1376 × 768 px) |
| Resolución Base del Motor | **800 × 450 px** (16:9, 60 FPS en Pygame 2.6.1) |
| Estado | **Interfaces y fondos integrados; personajes conservan arte procedural** |

> **Nota de la versión entregada (2026-12-02):** la Fase 004B integra los fondos
> ilustrados de todas las escenas, `apolo_luna.png` y `profile_dahiana.png`.
> Personajes, enemigos, plataformas y efectos siguen dibujándose proceduralmente
> con Pygame y `src/systems/graphics.py`. El pipeline de spritesheets permanece
> como ruta de producción futura; ver ADR-014 y ADR-020 en `decisions.md`.

---

## 1. Dirección Artística Oficial: 2D Ilustrado / Cartoon

Se adopta oficialmente la **Dirección Artística A: 2D Ilustrado / Cartoon** con acabado de videojuego comercial de desplazamiento lateral (*run and gun*), alineada directamente con la portada oficial `assets/images/tittle_screen.png` e inspirada en la expresividad y fluidez de animación tradicional 2D (*Cuphead*, *Rayman Legends*, *Monster Boy and the Cursed Kingdom*).

### 1.1 Reglas Visuales Obligatorias

1. **Estética 2D ilustrada/cartoon comercial:** Trazo limpio de tinta oscura con grosor modulado (*lineart* definido), sombreado cel-shading suave de 2 a 3 tonos por material y luces de borde (*rim lighting*) cálidas para despegar a los personajes del fondo.
2. **Expresividad y lectura de silueta:** Proporciones estilizadas y consistentes; cada pose clave (*keyframe*) debe reconocerse de inmediato a escala de juego en una ventana de **800 × 450 px**.
3. **Fondos pintados por capas:** Escenarios con riqueza de detalles ambientales (vegetación tropical, ruinas ancestrales de piedra con glifos, neblina, agua y formaciones rocosas) separados por planos de profundidad (*parallax*).
4. **Paleta tropical vibrante e iluminación coherente:** Colores saturados y cálidos con alto contraste de valor entre el plano jugable (frente bien definido) y los planos de fondo (menor contraste y ligero desaturado atmosférico).
5. **Animación lateral fluida (*side-view*):** Poses dinámicas con principios clásicos de animación (*squash & stretch* moderado, anticipación, *follow-through* en cabello, pañoleta, orejas y cola).
6. **Prohibición de mezcla de estilos:**
   - **PROHIBIDO** utilizar *pixel art*.
   - **PROHIBIDO** mantener primitivas geométricas de Pygame (`pygame.draw.*`) como arte definitivo cuando el recurso esté integrado.
   - **PROHIBIDO** mezclar renders 3D fotorrealistas, vectores planos sin línea o estilos dispares entre personajes, enemigos y escenarios.

---

## 2. Biblia de Consistencia de Personajes (Referencias Maestras)

Los diseños presentes en `assets/images/tittle_screen.png` constituyen la **referencia maestra inmutable**. Ningún prompt o lámina generada en Gemini debe rediseñar arbitrariamente sus rasgos, vestimenta o paleta.

### 2.1 Dahiana (Protagonista)

- **Fisionomía:** Joven exploradora colombiana de piel bronceada cálida, complexión ágil, ojos cafés grandes y expresivos, cejas definidas y cabello castaño oscuro largo y suelto con mechones dinámicos que reaccionan al movimiento.
- **Vestimenta y equipo (según portada):**
  - Pañoleta/bandana **roja** al cuello.
  - Top/camiseta corta sin mangas color **crema / blanco hueso**.
  - Pantalón cargo de exploración color **verde oliva** con bolsillos laterales y cinturón de cuero marrón con hebilla metálica.
  - Guantes tácticos sin dedos (*fingerless*) color **gris carbón / negro** en ambas manos.
  - Botas de montaña altas color **cuero marrón** con cordones oscuros y suela gruesa.
  - Mochila de campo color **marrón cuero/lona** con correas sobre los hombros.
  - Aretes pequeños tipo argolla dorada.
- **Arma / Disparo:** Dispositivo o blaster compacto de energía ancestral acoplado a la mano adelantada, coherente con los proyectiles luminosos del juego.

### 2.2 Apolo (Compañero Canino — Habilidad: *Rastreo*)

- **Raza y morfología:** Husky siberiano de pelaje **beige/arena dorado y blanco**, orejas triangulares erguidas, cola tupida curvada hacia arriba en forma de hoz y expresión alerta/alegre.
- **Distintivos obligatorios (según portada):**
  - Manto superior, dorso y contorno facial en tono **beige/leonado cálido**; máscara facial, pecho, vientre y patas en **blanco crema**, con dos manchas claras sobre los ojos.
  - **Arnés táctico de pecho color azul cobalto/acero** con bordes oscuros y hebilla pectoral.

### 2.3 Luna (Compañera Canina — Habilidad: *Bloqueo*)

- **Raza y morfología:** Labradora retriever de pelaje **negro azabache brillante** con sombreado azulado/gris oscuro para definir volumen, orejas caídas medianas y cola estilizada.
- **Distintivos obligatorios (según portada):**
  - **Pequeña mancha blanca en el pecho** (en forma de estrella/punta).
  - **Pañoleta/bandana roja** anudada al cuello (a juego con la pañoleta de Dahiana).

---

## 3. Sincronización entre Física Actual y Visuales (Hitbox vs. Sprite Frame)

Para no romper la simulación determinista ni las 10 pruebas automatizadas de la Fase 003 (`tests/test_gameplay.py`), **la caja de colisión física (`self.rect`) permanece intacta** y el sprite ilustrado se dibuja anclado a ella con un margen visual (*padding*) para cabello, armas, hocico, cola y efectos.

| Entidad | Hitbox Física (`self.rect`) | Celda de Render en Pantalla (1×) | Celda de Producción en Gemini (2× HD) | Punto de Anclaje (Pivote) |
| --- | --- | --- | --- | --- |
| **Dahiana** (`Player`) | `26 × 46 px` | `64 × 64 px` | `128 × 128 px` | `midbottom`: `(32, 60)` a 1× / `(64, 120)` a 2× |
| **Apolo** (`Companion`) | `36 × 26 px` | `64 × 48 px` | `128 × 96 px` | `midbottom`: `(32, 44)` a 1× / `(64, 88)` a 2× |
| **Luna** (`Companion`) | `36 × 26 px` | `64 × 48 px` | `128 × 96 px` | `midbottom`: `(32, 44)` a 1× / `(64, 88)` a 2× |
| **Enemigo Básico** (`Enemy`) | `34 × 30 px` | `64 × 56 px` | `128 × 112 px` | `midbottom`: `(32, 52)` a 1× / `(64, 104)` a 2× |
| **Enemigo Artillero / Élite** | `38 × 44 px` | `72 × 68 px` | `144 × 136 px` | `midbottom`: `(36, 64)` a 1× / `(72, 128)` a 2× |
| **Guardián Coloso / Jefe** | `64 × 76 px` | `112 × 112 px` | `224 × 224 px` | `midbottom`: `(56, 106)` a 1× / `(112, 212)` a 2× |
| **Proyectil** (`Projectile`) | `12 × 6 px` | `28 × 16 px` | `56 × 32 px` | `center`: `(14, 8)` a 1× / `(28, 16)` a 2× |

### 3.1 Regla de Anclaje (`midbottom`) y Orientación

- **Suelo constante:** Todos los personajes terrestres se alinean haciendo coincidir el punto `foot_anchor` del fotograma con `self.rect.midbottom` (convertido a pantalla mediante `camera.apply(self.rect)`). Los 4 px inferiores de la celda a escala 1× se reservan para que las botas o patas pisen ligeramente dentro del borde de pasto/tierra de la plataforma sin flotar.
- **Dirección canónica:** Todos los spritesheets se producen mirando hacia la **DERECHA (`facing = +1`)**.
- **Inversión horizontal:** Cuando `facing == -1`, el cargador de sprites pre-cachea la superficie volteada con `pygame.transform.flip(frame, True, False)` al iniciar la escena, evitando transformaciones costosas en cada fotograma.
- **Punto de salida del disparo (`muzzle_anchor`):** En Dahiana, el cañón del arma en las animaciones `shoot` y `run_shoot` se sitúa a `(+22, -26)` px respecto al `midbottom` (a escala 1×), sincronizado con `Player.muzzle_position()`.

---

## 4. Estructura de Directorios y Convenciones de Nombres

Todos los recursos visuales deben ubicarse bajo `assets/images/` en formato **PNG RGBA de 32 bits** (con canal alfa real, salvo la capa `sky` de fondo que puede ser RGB de 24 bits):

```text
assets/
└── images/
    ├── tittle_screen.png                      # Portada maestra existente (1376 × 768)
    ├── characters/
    │   ├── dahiana/
    │   │   ├── chr_dahiana_idle_sheet.png
    │   │   ├── chr_dahiana_run_sheet.png
    │   │   ├── chr_dahiana_run_shoot_sheet.png
    │   │   ├── chr_dahiana_jump_sheet.png
    │   │   ├── chr_dahiana_fall_sheet.png
    │   │   ├── chr_dahiana_shoot_sheet.png
    │   │   ├── chr_dahiana_hurt_sheet.png
    │   │   └── chr_dahiana_defeat_sheet.png
    │   ├── apolo/
    │   │   ├── cmp_apolo_idle_sheet.png
    │   │   ├── cmp_apolo_run_sheet.png
    │   │   ├── cmp_apolo_jump_sheet.png
    │   │   ├── cmp_apolo_howl_sheet.png       # Habilidad Rastreo
    │   │   └── cmp_apolo_portrait.png         # Icono HUD / Selector
    │   └── luna/
    │       ├── cmp_luna_idle_sheet.png
    │       ├── cmp_luna_run_sheet.png
    │       ├── cmp_luna_jump_sheet.png
    │       ├── cmp_luna_bark_sheet.png        # Habilidad Bloqueo
    │       └── cmp_luna_portrait.png          # Icono HUD / Selector
    ├── enemies/
    │   ├── enm_stalker_patrol_sheet.png
    │   ├── enm_stalker_distracted_sheet.png
    │   ├── enm_stalker_hurt_sheet.png
    │   └── enm_stalker_defeat_sheet.png
    ├── stages/
    │   └── stage_01_costa/
    │       ├── bg_costa_01_sky.png            # Capa 1: cielo y sol (800 × 450)
    │       ├── bg_costa_02_far_mountains.png  # Capa 2: acantilados e isla lejana (1200 × 450)
    │       ├── bg_costa_03_sea_shore.png      # Capa 3: mar turquesa y espuma (1600 × 450)
    │       ├── bg_costa_04_mid_jungle.png     # Capa 4: palmeras y arco de ruina (2200 × 450)
    │       ├── fg_costa_05_foliage.png        # Capa 5: helechos de primer plano (2600 × 450)
    │       └── tiles_costa_platforms.png      # Tileset / piezas de suelo y plataformas
    └── vfx/
        ├── vfx_muzzle_flash_sheet.png
        ├── vfx_projectile_energy_sheet.png
        ├── vfx_projectile_impact_sheet.png
        ├── vfx_apolo_sonic_wave_sheet.png
        └── vfx_luna_shield_bubble_sheet.png
```

### 4.1 Reglas de Nomenclatura

- Todo en `snake_case`, minúsculas, sin espacios, sin tildes ni caracteres especiales.
- Prefijos estandarizados:
  - `chr_` → protagonista jugable (`dahiana`).
  - `cmp_` → compañeros caninos (`apolo`, `luna`).
  - `enm_` → enemigos (`stalker`, etc.).
  - `bg_` / `fg_` / `tiles_` → capas de escenario y plataformas.
  - `vfx_` → efectos visuales y proyectiles.
  - `ui_` → retratos, medallas y marcos de interfaz.
- Sufijo `_sheet.png` para tiras horizontales de animación (*horizontal strip* de 1 sola fila).

---

## 5. Catálogo de Animaciones, Recortes y Velocidades (FPS)

Cada animación se entrega en un archivo **PNG independiente por acción** dispuesto como **tira horizontal de 1 fila (`1 × N` celdas de igual tamaño)** sin bordes ni líneas divisorias entre celdas.

### 5.1 Dahiana (`assets/images/characters/dahiana/`)

Celda de producción: **`128 × 128 px`** → Escala de juego: **`64 × 64 px`** | Pivote: `(64, 120)` en 2× / `(32, 60)` en 1×.

| Estado | Archivo | Fotogramas (`N`) | Tamaño Tira (2×) | Tamaño Tira (1×) | FPS Animación | Bucle (`loop`) | Notas de Animación (Estilo Cartoon) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Idle** | `chr_dahiana_idle_sheet.png` | 6 | `768 × 128` | `384 × 64` | 10 FPS | Sí | Respiración rítmica, leve brisa en el cabello y pañoleta roja. |
| **Run** | `chr_dahiana_run_sheet.png` | 8 | `1024 × 128` | `512 × 64` | 14 FPS | Sí | Ciclo de carrera enérgico con torso inclinado, rebote de cabello y mochila. |
| **Run + Shoot** | `chr_dahiana_run_shoot_sheet.png` | 8 | `1024 × 128` | `512 × 64` | 14 FPS | Sí | Tren inferior idéntico a `run`, brazo adelantado firme apuntando al frente. |
| **Jump (Subida)** | `chr_dahiana_jump_sheet.png` | 3 | `384 × 128` | `192 × 64` | 12 FPS | No | Impulso con estiramiento vertical (*stretch*) y rodilla elevada. |
| **Fall (Caída)** | `chr_dahiana_fall_sheet.png` | 3 | `384 × 128` | `192 × 64` | 12 FPS | Sí | Cabello y pañoleta flotando hacia arriba mientras desciende. |
| **Shoot (Quieta)** | `chr_dahiana_shoot_sheet.png` | 4 | `512 × 128` | `256 × 64` | 18 FPS | No | Anticipación corta, retroceso (*recoil*) expresivo del brazo y recuperación. |
| **Hurt** | `chr_dahiana_hurt_sheet.png` | 3 | `384 × 128` | `192 × 64` | 12 FPS | No | Expresión de impacto y arco de retroceso. |
| **Defeat** | `chr_dahiana_defeat_sheet.png` | 5 | `640 × 128` | `320 × 64` | 10 FPS | No | Cae de rodillas agotada apoyando una mano en el suelo. |

### 5.2 Compañeros: Apolo y Luna (`assets/images/characters/apolo/` y `luna/`)

Celda de producción: **`128 × 96 px`** → Escala de juego: **`64 × 48 px`** | Pivote: `(64, 88)` en 2× / `(32, 44)` en 1×.

| Estado | Archivo (`<kind>` = `apolo` / `luna`) | Fotogramas (`N`) | Tamaño Tira (2×) | Tamaño Tira (1×) | FPS Animación | Bucle (`loop`) | Notas de Animación |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Idle** | `cmp_<kind>_idle_sheet.png` | 6 | `768 × 96` | `384 × 48` | 10 FPS | Sí | Jadeo amistoso, movimiento alegre de cola y orejas atentas. |
| **Run** | `cmp_<kind>_run_sheet.png` | 6 | `768 × 96` | `384 × 48` | 15 FPS | Sí | Galope canino en 4 tiempos: extensión, vuelo, recogida y apoyo. |
| **Jump / Air** | `cmp_<kind>_jump_sheet.png` | 3 | `384 × 96` | `192 × 48` | 12 FPS | No | Salto arqueado idéntico en energía a la pose de Apolo en la portada. |
| **Ability** | `cmp_apolo_howl_sheet.png` / `cmp_luna_bark_sheet.png` | 5 | `640 × 96` | `320 × 48` | 12 FPS | No | Apolo aúlla/olfatea emitiendo ondas ámbar; Luna planta las patas y ladra proyectando energía cian. |
| **Portrait** | `cmp_<kind>_portrait.png` | 1 | `160 × 160` | `80 × 80` | Estático | — | Busto expresivo para las tarjetas de selección y el panel inferior izquierdo del HUD. |

### 5.3 Enemigos (`assets/images/enemies/`)

Celda de producción (Enemigo Básico — Acechador de Ruinas): **`128 × 112 px`** → Escala de juego: **`64 × 56 px`** | Pivote: `(64, 104)` en 2× / `(32, 52)` en 1×.

| Estado | Archivo | Fotogramas (`N`) | Tamaño Tira (2×) | Tamaño Tira (1×) | FPS Animación | Bucle (`loop`) | Notas de Animación |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Patrol** | `enm_stalker_patrol_sheet.png` | 6 | `768 × 112` | `384 × 56` | 12 FPS | Sí | Criatura/guardián corrupto de piedra y selva con ojos rojizos brillantes y marcha pesada. |
| **Distracted** | `enm_stalker_distracted_sheet.png` | 4 | `512 × 112` | `256 × 56` | 8 FPS | Sí | Mareado o confundido mirando a los lados con signo `!` dorado flotante (habilidad de Apolo). |
| **Hurt** | `enm_stalker_hurt_sheet.png` | 2 | `256 × 112` | `128 × 56` | 16 FPS | No | Contracción de impacto (se combina con tintado blanco `BLEND_RGB_ADD` durante `0.12 s`). |
| **Defeat** | `enm_stalker_defeat_sheet.png` | 5 | `640 × 112` | `320 × 56` | 14 FPS | No | Se fragmenta y disipa en humo/hojas tropicales estilo cartoon. |

### 5.4 Efectos Visuales y Proyectiles (`assets/images/vfx/`)

| Efecto | Archivo | Celda (2×) | Celda (1×) | Fotogramas (`N`) | FPS | Bucle | Pivote |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Fogonazo (`Muzzle`)** | `vfx_muzzle_flash_sheet.png` | `64 × 64` | `32 × 32` | 3 | 24 FPS | No | `center` |
| **Proyectil de Energía** | `vfx_projectile_energy_sheet.png` | `56 × 32` | `28 × 16` | 4 | 18 FPS | Sí | `center` |
| **Impacto de Proyectil** | `vfx_projectile_impact_sheet.png` | `64 × 64` | `32 × 32` | 4 | 20 FPS | No | `center` |
| **Onda de Rastreo (Apolo)** | `vfx_apolo_sonic_wave_sheet.png` | `160 × 160` | `80 × 80` | 5 | 15 FPS | No | `center` |
| **Escudo Protector (Luna)** | `vfx_luna_shield_bubble_sheet.png` | `160 × 160` | `80 × 80` | 6 | 12 FPS | Sí | `center` |

---

## 6. Especificación de Fondos por Capas (Parallax) y Plataformas

El escenario actual mide **`2600 × 450 px`** con ventana de cámara de **`800 × 450 px`**. Para sustituir el dibujo procedural de `Level._build_background()` por arte ilustrado rico en profundidad sin desperdiciar memoria, el fondo se divide en **5 capas con factor de paralelaje (`parallax_factor`)**:

$$\text{screen\_x} = -\text{round}(\text{camera.x} \times \text{parallax\_factor})$$

| Orden | Archivo | Dimensiones (1×) | Factor Parallax | Transparencia | Contenido Ilustrado |
| --- | --- | --- | --- | --- | --- |
| **1 (Fondo fijo)** | `bg_costa_01_sky.png` | `800 × 450 px` | `0.00` | No (RGB) | Cielo tropical celeste/dorado, sol radiante y nubes altas iluminadas. |
| **2 (Lejano)** | `bg_costa_02_far_mountains.png` | `1200 × 450 px` | `0.22` | Sí (RGBA) | Acantilados costeros lejanos, islote con palmeras en el horizonte y aves distantes. |
| **3 (Medio-lejano)** | `bg_costa_03_sea_shore.png` | `1600 × 450 px` | `0.44` | Sí (RGBA) | Mar turquesa con reflejos, olas espumosas llegando a la arena y rocas costeras. |
| **4 (Medio)** | `bg_costa_04_mid_jungle.png` | `2200 × 450 px` | `0.78` | Sí (RGBA) | Palmeras tropicales, vegetación frondosa y pórticos de piedra ancestral con glifos tallados (como el arco izquierdo de la portada). |
| **5 (Plano jugable)** | `tiles_costa_platforms.png` | Atlas `512 × 256 px` | `1.00` | Sí (RGBA) | Bloques modulares de suelo (`96 × 62 px`: borde izquierdo, tramo central repetible, borde derecho) y plataformas flotantes de piedra cubierta de musgo (`48 × 24 px`). |
| **6 (Primer plano)** | `fg_costa_05_foliage.png` | `2600 × 450 px` | `1.12` | Sí (RGBA) | Siluetas suaves de hojas de palma y helechos en los bordes inferiores que pasan por delante sin tapar la lectura de plataformas. |

---

## 7. Pipeline de Integración Técnica en Pygame

Cuando se reciban las láminas generadas en Gemini, la integración en el motor seguirá cuatro reglas de ingeniería para mantener **60 FPS constantes** y compatibilidad con pruebas headless (`SDL_VIDEODRIVER=dummy`):

1. **Limpieza y normalización del spritesheet (pre-proceso):**
   - Gemini suele generar imágenes con fondo sólido o damero falso. Antes de guardar en `assets/images/`, cada lámina se recorta en celdas exactas (`128 × 128`, `128 × 96`, etc.), se elimina el fondo dejando **canal alfa real (`alpha = 0`)** y se verifica que los pies del personaje descansen exactamente sobre la línea `y = foot_anchor_y` en todos los fotogramas de la tira.
2. **Carga única y caché en memoria (`SpriteSheetLoader`):**
   - Las imágenes se cargan **una sola vez** al inicializar el recurso con `pygame.image.load(path).convert_alpha()`.
   - Cada celda se extrae con `sheet.subsurface(pygame.Rect(i * cell_w, 0, cell_w, cell_h))`, se escala con `pygame.transform.smoothscale(frame, target_size)` a resolución 1× y se almacena tanto la lista `frames_right` como `frames_left` (pre-invertida con `pygame.transform.flip`).
3. **Avance por tiempo real (`dt`):**
   - El índice de fotograma nunca depende de un contador de ciclos fijo, sino del tiempo acumulado:
     ```python
     frame_index = int(self.anim_time * clip.fps)
     frame_index = frame_index % len(clip.frames) if clip.loop else min(frame_index, len(clip.frames) - 1)
     ```
4. **Fallback seguro:**
   - Si algún archivo `.png` aún no está presente en `assets/images/`, la entidad conserva su método vectorial actual como *fallback*, garantizando que el juego y las pruebas unitarias nunca fallen por un asset ausente durante la transición artística.

---

## 8. Especificaciones Listas para Producción en Gemini (Prompts y Parámetros)

Para producir los recursos en **Gemini** con máxima consistencia respecto a `assets/images/tittle_screen.png`, adjunta siempre `assets/images/tittle_screen.png` como **imagen de referencia** junto con las siguientes especificaciones técnicas:

### 8.1 Reglas Globales para todas las Peticiones a Gemini

- **Imagen de referencia adjunta:** `assets/images/tittle_screen.png`.
- **Estilo exigido en cada prompt:**
  > *"2D hand-drawn commercial cartoon game art, clean dark ink outlines with varied line weight, vibrant tropical colors, smooth 2-tone cel-shading with warm rim lighting, matching the exact character design of the attached reference image. Side-view profile (orthographic 2D platformer perspective). NO pixel art, NO 3D render, NO chibi distortion."*
- **Fondo para recortar con precisión:** Pedir fondo **magenta cromático uniforme (`#FF00FF`) o verde croma puro (`#00FF00`) sin sombras proyectadas en el suelo**, o transparencia PNG directa, dado que ninguno de los tres personajes usa `#FF00FF` ni `#00FF00` en su paleta.
- **Disposición de lámina:** Pedir una **tira horizontal única (`single horizontal row sprite sheet`)** con separación uniforme y línea de suelo común.

### 8.2 Lote 1 — Prompts para Dahiana

1. **`chr_dahiana_idle_sheet.png` (6 fotogramas, vista lateral derecha):**
   > *"Using the female explorer from the attached reference image (Dahiana: tan skin, long dark brown hair, red neckerchief, cream sleeveless crop top, olive green cargo pants with brown belt, fingerless dark gloves, brown hiking boots, brown backpack), create a 2D cartoon game sprite sheet of a 6-frame IDLE breathing animation in strict side-view facing right, arranged in a single horizontal row on a flat solid #00FF00 chroma green background. Consistent proportions, feet aligned on the same baseline, holding a compact ancestral energy pistol in her right hand."*
2. **`chr_dahiana_run_sheet.png` (8 fotogramas, vista lateral derecha):**
   > *"Using the exact same female explorer Dahiana from the reference image, create a 2D cartoon game sprite sheet of an 8-frame full RUN CYCLE in strict side-view facing right, arranged in a single horizontal row on a flat solid #00FF00 background. Dynamic Cuphead/Rayman-inspired fluid cartoon motion, hair and red neckerchief flowing back, consistent height and foot baseline across all 8 frames."*
3. **`chr_dahiana_jump_sheet.png` y `chr_dahiana_fall_sheet.png` (6 fotogramas combinados: 3 subida + 3 caída):**
   > *"Using the exact same female explorer Dahiana from the reference image, create a 2D cartoon game sprite sheet of 6 JUMP AND FALL poses in strict side-view facing right (frames 1-3 upward jump launch and apex, frames 4-6 downward airborne fall with hair floating up), arranged in a single horizontal row on a flat solid #00FF00 background."*
4. **`chr_dahiana_shoot_sheet.png` y `chr_dahiana_hurt_sheet.png` (4 fotogramas disparo + 3 fotogramas daño):**
   > *"Using the exact same female explorer Dahiana from the reference image, create a 2D cartoon game sprite sheet in strict side-view facing right on a flat solid #00FF00 background: 4 frames of standing SHOOT action with expressive cartoon recoil, followed by 3 frames of HURT/knockback reaction."*

### 8.3 Lote 2 — Prompts para Apolo y Luna

1. **`cmp_apolo_*_sheet.png` (Husky beige y blanco con arnés azul):**
   > *"Using the beige/tan and white Siberian Husky dog with the blue chest harness from the left side of the attached reference image (Apolo), create a 2D cartoon game sprite sheet in strict side-view facing right on a flat solid #00FF00 background. Single horizontal row containing: 4 IDLE frames, 6 GALLOP RUN cycle frames, 2 JUMP frames, and 3 HOWL/TRACKING ability frames. Keep the exact cartoon outline and color palette from the reference."*
2. **`cmp_luna_*_sheet.png` (Labradora negra con pañoleta roja y mancha blanca en el pecho):**
   > *"Using the black Labrador dog with the red neck bandana and small white chest patch from the right side of the attached reference image (Luna), create a 2D cartoon game sprite sheet in strict side-view facing right on a flat solid #00FF00 background. Single horizontal row containing: 4 IDLE frames, 6 GALLOP RUN cycle frames, 2 JUMP frames, and 3 DEFENSIVE BARK ability frames. Keep the exact cartoon outline and color palette from the reference."*

### 8.4 Lote 3 — Prompts para Enemigos, Escenario Costero y VFX

1. **`enm_stalker_*_sheet.png` (Acechador de las Ruinas Costeras):**
   > *"In the exact same 2D hand-drawn commercial cartoon style and line weight as the attached reference image, create a side-view enemy sprite sheet facing right on a flat solid #00FF00 background: an ancient corrupted jungle-stone beast (quadruped guardian covered in cracked mossy stone and glowing red eyes). Single horizontal row: 6 patrol walk frames, 2 stunned/dizzy frames with a golden exclamation mark, and 4 crumbling defeat frames."*
2. **Capas del Escenario 1 (`stage_01_costa`):**
   > *"In the exact same 2D hand-drawn commercial cartoon art style and tropical color palette as the attached reference image (no characters, no text, no logo), paint a wide 16:9 side-scrolling platformer background of the Colombian Pacific coast: sunny sky with warm clouds, turquoise sea waves hitting a sandy beach, coastal cliffs, lush palm trees, and overgrown pre-Columbian carved stone ruins."*
3. **Tileset de Plataformas (`tiles_costa_platforms.png`) y VFX (`vfx_*`):**
   > *"In the exact same 2D hand-drawn commercial cartoon style as the attached reference image, create a game asset sheet on a flat solid #00FF00 background containing: (1) a repeatable side-view ground terrain block with lush tropical grass on top and rocky coastal soil below, (2) a floating carved stone platform covered in moss and vines, (3) a glowing golden-amber energy projectile with trail and impact burst, and (4) a translucent cyan spherical shield bubble."*

---

## 9. Recursos de interfaz integrados — Fase 004B

La auditoría física confirmó los siguientes archivos. No se presupone la existencia
de ninguna ruta y no se dibuja texto adicional dentro de las imágenes.

| Archivo | Dimensiones / formato | Integración |
| --- | --- | --- |
| `screens/main_menu_bg.jpg` | 1376 × 768, JPEG | Menú; fallback y candidatos alternativos porque el PNG no existe. |
| `screens/level_select_bg.png` | 1376 × 768, PNG | Fondo del selector; no contiene título impreso. |
| `screens/help_bg.png` | 1376 × 768, PNG | Ayuda; contiene “Campamento del Explorador”. |
| `screens/scores_bg.png` | 1376 × 768, PNG | Puntajes; contiene BARKBORN y “El Salón de las Leyendas”. |
| `screens/credits_bg.png` | 1376 × 768, PNG | Créditos; atardecer sin texto impreso. |
| `screens/apolo_luna.png` | 2702 × 1536, PNG | Selector de compañero; contiene los dos rótulos de elección. |
| `profile_dahiana.png` | 209 × 128, PNG | Recorte *cover* y máscara circular de 44 px en el HUD. |
| `stages/stage_0*/background.png` | 2496 × 432, PNG | Fondo de nivel y miniatura de cada `LevelCard`. |

`src/ui/assets.py` aplica carga única por ruta y tamaño, `convert()`/`convert_alpha()`,
escalado *cover* con recorte centrado y caché de retratos. Si un recurso falta, la
pantalla recibe un fondo procedural de respaldo con aviso y sigue funcionando.
`src/ui/components.py` aporta los botones, paneles, tarjetas e iconos como objetos
reales de Pygame. Los controles y botones nunca se rasterizan dentro del arte.

El HUD usa un lenguaje visual distinto al de los menús: paneles pequeños de cristal,
líneas finas y espacio libre alrededor del área jugable. La insignia “AVENTURA SIN
LÍMITES” fue retirada. El portal, las estelas, el polvo y las partículas ambientales
aportan movimiento sin tocar hitboxes ni reglas. Evidencia: capturas 02–17 en
`docs/screenshots/` y validación en `tests/test_interfaces.py`.
