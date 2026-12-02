# BARKBORN — Documento de Diseño de Juego (GDD)

> **Estado:** versión final implementada.
>
> Este documento describe el diseño real de BARKBORN y su correspondencia con la
> implementación incluida en el repositorio. Todas las cifras, nombres, biomas,
> reglas y capturas corresponden al código de `src/`, a los niveles de
> `niveles/` y a las pruebas de `tests/`.

## Índice

1. [Información del documento](#1-información-del-documento)
2. [Visión general](#2-visión-general)
3. [Público objetivo y plataformas](#3-público-objetivo-y-plataformas)
4. [Narrativa e historia](#4-narrativa-e-historia)
5. [Personajes](#5-personajes)
6. [Mundo y biomas](#6-mundo-y-biomas)
7. [Diseño de niveles](#7-diseño-de-niveles)
8. [Mecánicas principales](#8-mecánicas-principales)
9. [Controles](#9-controles)
10. [Combate y enemigos](#10-combate-y-enemigos)
11. [Progresión y dificultad](#11-progresión-y-dificultad)
12. [Interfaz y experiencia de usuario](#12-interfaz-y-experiencia-de-usuario)
13. [Dirección artística](#13-dirección-artística)
14. [Diseño sonoro y música](#14-diseño-sonoro-y-música)
15. [Requisitos técnicos](#15-requisitos-técnicos)
16. [Alcance, riesgos y fuera de alcance](#16-alcance-riesgos-y-fuera-de-alcance)
17. [Plan de producción y entregables](#17-plan-de-producción-y-entregables)

---

## 1. Información del documento

| Campo | Valor |
| --- | --- |
| Proyecto | BARKBORN |
| Documento | Documento de Diseño de Juego (GDD) |
| Versión | 1.1 — rediseño visual de interfaces |
| Fecha | 2026-12-02 |
| Autoría | Daniel Alberto Trujillo Franco y equipo BARKBORN |
| Curso | IS623 — Computación Gráfica |
| Institución | Universidad Tecnológica de Pereira |
| Estado | Implementado y verificado |
| Idioma | Español |
| Motor | Pygame 2.6.1 sobre Python 3.13.17 |
| Resolución | 800 × 450 px, 16:9, 60 FPS objetivo |

### 1.1 Registro de cambios

| Versión | Fecha | Cambio |
| --- | --- | --- |
| 0.1 | 2026-12-01 | Estructura inicial del GDD y decisiones tecnológicas. |
| 0.5 | 2026-12-01 | Definición de la dirección artística 2D ilustrada/cartoon. |
| 0.9 | 2026-12-02 | Campaña de cuatro biomas, combate, compañeros y HUD implementados. |
| 1.0 | 2026-12-02 | Documento final, capturas de evidencia, pruebas y checklist de entrega. |
| 1.1 | 2026-12-02 | Fase 004B: fondos de escenas, componentes, selector Apolo/Luna, HUD limpio y dinamismo visual. |

### 1.2 Documentos relacionados

- [`docs/SDD/architecture.md`](SDD/architecture.md) — arquitectura y módulos.
- [`docs/SDD/decisions.md`](SDD/decisions.md) — decisiones de arquitectura (ADR).
- [`docs/SDD/visual-asset-pipeline.md`](SDD/visual-asset-pipeline.md) — pipeline y biblia visual.
- [`docs/DEMO_VIDEO.md`](DEMO_VIDEO.md) — guion del video demostrativo.
- [`docs/CHECKLIST_ENTREGA.md`](CHECKLIST_ENTREGA.md) — checklist final de entrega.
- [`README.md`](../README.md) — instalación, ejecución y pruebas.

---

## 2. Visión general

**BARKBORN** es un videojuego 2D de acción lateral del género *run and gun*,
protagonizado por **Dahiana**, una exploradora colombiana que recorre
cuatro biomas del país acompañada por uno de sus dos perros: **Apolo** o
**Luna**. La aventura combina desplazamiento, salto de precisión, disparo de
energía y habilidades de apoyo caninas en escenarios ilustrados con estética
cartoon.

El juego se entrega como una campaña corta y completa de cuatro niveles, con
menús, ayuda, créditos, selector de nivel, tabla de puntajes persistente y
guardado de récords en JSON. La experiencia está pensada para completarse en
una sesión de 8 a 15 minutos, con rejugabilidad basada en puntaje, tiempo y
elección de compañero.

### 2.1 Pilares de diseño

| Pilar | Descripción | Implementación |
| --- | --- | --- |
| **Aventura colombiana** | Cuatro biomas reconocibles del país, cada uno con paleta, vegetación y arquitectura propias. | `niveles/level_0*.json` y `src/world/level.py`. |
| **Dúo inseparable** | El compañero no es decorativo: su habilidad cambia el ritmo del combate. | Apolo distrae; Luna protege. Enfriamiento compartido de 12 s. |
| **Acción legible y accesible** | Controles simples, feedback inmediato, HUD que se lee de un vistazo. | Movimiento A/D, salto con ESPACIO/W/↑, disparo con J, habilidad con E. |
| **Identidad cartoon** | Arte luminoso, contornos de tinta y animación expresiva, sin pixel art. | Dibujo procedural con contornos, cel-shading y efectos de partículas. |
| **Rigor gráfico** | Los algoritmos de rasterización y transformación son propios, no delegados al motor. | Bresenham, punto medio, Bézier y matrices 2D en `src/systems/graphics.py`. |

### 2.2 Bucle de juego

```text
Menú principal
   └── JUGAR / NIVELES
         └── Selección de compañero (Apolo o Luna)
               └── Nivel 1: Costa Pacífica
                     └── Nivel 2: Selva Amazónica
                           └── Nivel 3: Páramo Andino
                                 └── Nivel 4: Desierto de La Tatacoa
                                       └── Victoria de campaña
                                             └── Salón de la fama
```

Cada nivel sigue este ciclo interno:

1. **Explorar** la plataforma y recoger monedas, botiquines y relámpagos.
2. **Combatir** enemigos cuerpo a cuerpo y a distancia.
3. **Despejar** la zona: al eliminar a todos los enemigos se activa `CLEARED`.
4. **Avanzar** hasta el portal de piedra para completar el nivel.
5. **Continuar** al siguiente bioma conservando salud y puntaje.

---

## 3. Público objetivo y plataformas

### 3.1 Público objetivo

- **Edad recomendada:** 12 años en adelante.
- **Perfil:** estudiantes y jugadores ocasionales aficionados a los plataformas
  y al *run and gun* clásico, así como personas interesadas en proyectos
  académicos de computación gráfica.
- **Sesión media:** 8 a 15 minutos para una campaña completa; 2 a 4 minutos por
  nivel.
- **Competencia:** jugadores que buscan mejorar puntaje y tiempo en el Salón de
  la Fama.

### 3.2 Clasificación de contenido

| Criterio | Valor |
| --- | --- |
| Violencia | Fantasía cartoon, sin sangre ni gore; enemigos se disuelven en partículas. |
| Lenguaje | Apto para todo público. |
| Miedo | Leve; criaturas púrpuras estilizadas. |
| Apuestas / compras | Ninguna. |
| Online | No requiere conexión. |

### 3.3 Plataformas

| Plataforma | Estado | Requisitos |
| --- | --- | --- |
| Windows 10/11 | Objetivo principal | Python 3.13 y Pygame 2.6.1. |
| Linux | Compatible | Python 3.13, SDL2 disponible. |
| macOS | Compatible | Python 3.13, Pygame con ruedas oficiales. |
| Navegador | Fuera de alcance | No se compila a WebAssembly. |
| Móvil | Fuera de alcance | No hay controles táctiles. |

La ventana es de **800 × 450 píxeles** y se puede ejecutar sin ventana visible
para pruebas y capturas usando los drivers `dummy` de SDL.

---

## 4. Narrativa e historia

### 4.1 Premisa

Dahiana encuentra en el taller de su abuela un mapa de cuero cosido con
hebras doradas. El mapa no señala tesoros: señala **cuatro santuarios de los
gigantes**, guardianes de piedra que protegían los equilibrios de la costa, la
selva, el páramo y el desierto. Algo los ha corrompido y las criaturas púrpuras
han ocupado los caminos.

Con su bláster ancestral al hombro y sus perros Apolo y Luna como única
compañía, Dahiana decide recorrer los cuatro biomas, restaurar los santuarios y
descubrir qué despertó a los gigantes.

### 4.2 Arco narrativo

| Acto | Espacio | Conflicto | Resolución |
| --- | --- | --- | --- |
| **Inicio** | Costa Pacífica | Las ruinas de Bahía Solano están tomadas por acechadores. | Dahiana cruza el primer portal y confirma que el mapa es real. |
| **Desarrollo** | Selva Amazónica y Páramo Andino | Los escupidores y guardianes protegen templos antiguos; el camino se vuelve vertical. | Dahiana comprende que las criaturas custodian algo más antiguo que ellas. |
| **Clímax** | Desierto de La Tatacoa | Dos colosos solares bloquean la Ciudadela. | Dahiana los derrota y activa el portal final. |
| **Cierre** | Salón de la Fama | La aventura queda registrada. | El puntaje y el tiempo se guardan para futuras expediciones. |

### 4.3 Temas

- **Cuidado y compañía:** los perros no son herramientas, son parte del equipo.
- **Memoria y patrimonio:** ruinas, glifos y santuarios como herencia viva.
- **Valentía cotidiana:** una exploradora común frente a un misterio enorme.
- **Equilibrio natural:** cada bioma tiene una paleta y una temperatura emocional
  propias.

### 4.4 Tono

Aventura luminosa, optimista y familiar. El humor proviene de las expresiones
cartoon, los rebotes de los enemigos y los efectos exagerados; el peligro nunca
se presenta de forma explícita o sangrienta.

---

## 5. Personajes

### 5.1 Dahiana — protagonista

| Atributo | Detalle |
| --- | --- |
| Rol | Exploradora y única personaje jugable. |
| Edad | Joven adulta. |
| Origen | Costa Pacífica colombiana. |
| Rasgos | Piel bronceada, cabello castaño oscuro largo, pañoleta roja, top crema, pantalón cargo verde oliva, botas marrones, mochila de cuero. |
| Equipo | Bláster ancestral de energía, guantes sin dedos, aretes dorados. |
| Motivación | Restaurar los santuarios de los gigantes y proteger el legado de su abuela. |
| Habilidad | Movimiento, salto y disparo; recibe apoyo de un compañero. |
| Hitbox | 26 × 46 px. |
| Vida | 5 corazones. |

**Arco:** pasa de la curiosidad inicial a la responsabilidad de cerrar la
campaña. Su silueta se reconoce por la pañoleta roja y la mochila, que también
reaccionan al movimiento.

### 5.2 Apolo — compañero husky

| Atributo | Detalle |
| --- | --- |
| Rol | Compañero de apoyo ofensivo. |
| Raza | Husky siberiano beige/arena y blanco. |
| Distintivos | Arnés táctico azul cobalto, orejas erguidas, cola en hoz, máscara facial blanca. |
| Habilidad | **Rastreo**: distrae a todos los enemigos durante 4 s. |
| Enfriamiento | 12 s compartidos con la habilidad del compañero. |
| Comportamiento | Sigue a Dahiana, salta obstáculos y se detiene al usar la habilidad. |
| Hitbox | 36 × 26 px. |

### 5.3 Luna — compañera labradora

| Atributo | Detalle |
| --- | --- |
| Rol | Compañera de apoyo defensivo. |
| Raza | Labrador retriever negra con sombreado azulado. |
| Distintivos | Mancha blanca en el pecho y pañoleta roja. |
| Habilidad | **Bloqueo**: escudo de 6 s que absorbe el próximo impacto. |
| Enfriamiento | 12 s compartidos con la habilidad del compañero. |
| Comportamiento | Sigue a Dahiana, salta obstáculos y se detiene al usar la habilidad. |
| Hitbox | 36 × 26 px. |

### 5.4 Criaturas púrpuras — antagonistas

Bestias cuadrúpedas de color púrpura con crestas rosadas, ojos brillantes y
patas cortas. Fueron corrompidas por la energía de los santuarios. Se dividen
en cuatro roles: **acechador**, **guardián**, **escupidor** y **coloso**. No
tienen diálogo; su función es oponer resistencia y enseñar patrones.

### 5.5 Los gigantes — presencia narrativa

No aparecen como jefes finales. Son estatuas, arcos y relieves repartidos por
los escenarios. Su ausencia es parte del misterio: el jugador restaura sus
santuarios sin llegar a verlos despertar.

---

## 6. Mundo y biomas

La campaña recorre cuatro biomas de Colombia. Cada nivel tiene una paleta
propia, un **fondo ilustrado específico** (`assets/images/stages/`) y una mezcla
de plataformas, ruinas y vegetación. Si una imagen falta o no se puede leer, el
nivel activa su fondo procedural de respaldo sin cerrar el juego.

### 6.1 Tabla comparativa

| # | Bioma | Nombre del nivel | Subtítulo | Ancho | Enemigos | Coleccionables | Rasgo visual |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Costa Pacífica | Costa Pacífica | Ruinas de Bahía Solano | 2600 px | 5 | 8 | Mar turquesa, palmeras, arcos de piedra y velero. |
| 2 | Selva Amazónica | Selva Amazónica | Templo del Río Caquetá | 2750 px | 7 | 7 | Río verde, lianas, follaje denso y templos. |
| 3 | Páramo Andino | Páramo Andino | Santuario de los Frailejones | 2850 px | 7 | 7 | Cielo frío, frailejones, rocas y nieve. |
| 4 | Desierto de La Tatacoa | Desierto de La Tatacoa | Ciudadela del Coloso Solar | 3000 px | 8 | 7 | Mesetas rojizas, cactus, arena y sol intenso. |

### 6.2 Costa Pacífica

- **Paleta:** azul cielo, turquesa marino, arena clara y verde tropical.
- **Fondo:** sol cálido, montañas lejanas, mar con olas animadas, isla con
  palmeras, velero y rocas costeras.
- **Plano medio:** palmeras, arbustos, flores y arcos de ruina con glifos.
- **Plataformas:** suelo con borde de pasto y plataformas flotantes de piedra.
- **Lectura de juego:** nivel introductorio, con huecos amplios y enemigos
  básicos.

### 6.3 Selva Amazónica

- **Paleta:** verdes profundos, agua esmeralda y luz filtrada.
- **Fondo:** río selvático, troncos, lianas colgantes y follaje en capas.
- **Plano medio:** templos de piedra cubiertos de vegetación, palmas y flores.
- **Plataformas:** tierra húmeda y piedra con musgo.
- **Lectura de juego:** introduce más escupidores y un coloso; obliga a usar el
  compañero para controlar el espacio.

### 6.4 Páramo Andino

- **Paleta:** azul frío, gris piedra, verde plateado y amarillo de flores.
- **Fondo:** montañas, niebla, nieve en las cumbres y frailejones.
- **Plano medio:** santuarios de piedra, rocas y vegetación lanuda.
- **Plataformas:** roca cubierta de musgo y pasto alto.
- **Lectura de juego:** nivel de precisión; combina escupidores y guardianes en
  plataformas elevadas.

### 6.5 Desierto de La Tatacoa

- **Paleta:** naranja, rojo arcilla, ocre y turquesa del cielo.
- **Fondo:** mesetas, cañones, sol intenso y siluetas de cactus.
- **Plano medio:** ciudadela de piedra, arcos y cactus columnarios.
- **Plataformas:** arenisca rojiza y piedra clara.
- **Lectura de juego:** nivel final; dos colosos y la mayor densidad de
  escupidores.

### 6.6 Fondos ilustrados y parallax

La versión entregada usa **una imagen ilustrada por nivel**, de 2496 × 432 px,
que se escala de forma uniforme para cubrir el ancho exacto del nivel y se
recorta verticalmente anclando el borde inferior. La imagen se dibuja antes que
plataformas, enemigos, personajes y HUD, y acompaña a la cámara 1:1.

| Nivel | Archivo | Escala aplicada | Fondo |
| --- | --- | --- | --- |
| Costa Pacífica | `stage_01_costa/background.png` | 1.04× | Playa, palmeras y ruinas. |
| Selva Amazónica | `stage_02_amazonas/background.png` | 1.10× | Selva, río y templos. |
| Páramo Andino | `stage_03_paramo/background.png` | 1.14× | Montañas, niebla y frailejones. |
| Desierto de La Tatacoa | `stage_04_tatacoa/background.png` | 1.20× | Mesetas, cañones y cactus. |

`src/world/background.py` implementa el cargador con caché por
(ruta, ancho, alto), escalado proporcional, recorte inferior y respaldo seguro.
`LevelBackground` ya organiza el dibujo como una **lista de capas** con factor
de paralaje; hoy solo hay una capa con factor 1.0, por lo que **no se afirma que
exista parallax real**. La estructura permite añadir capas independientes en el
futuro sin cambiar el contrato de `Level.draw_background`.

El arte procedural anterior (cielo, mar, selva, plano cercano y primer plano)
se conserva como **fallback** cuando la imagen no existe o falla su carga. La
cámara sigue a Dahiana con suavizado y limita el desplazamiento a los bordes del
nivel.

---

## 7. Diseño de niveles

### 7.1 Estructura común

Todos los niveles comparten una estructura de datos JSON y una plantilla de
ritmo:

| Elemento | Cantidad | Función |
| --- | --- | --- |
| Plataformas | 12 | Suelo fragmentado y rutas elevadas. |
| Cajas / crates | 3 a 5 | Obstáculos sólidos y apoyo para saltos. |
| Puentes | 2 | Conexiones sobre huecos. |
| Peligros | 3 | Zonas que dañan al contacto. |
| Puntos de control | 2 | Faros que curan y fijan el reaparición. |
| Portal | 1 | Meta del nivel. |
| Enemigos | 5 a 8 | Combate principal. |
| Coleccionables | 7 a 8 | Monedas, botiquín y relámpago. |

### 7.2 Ritmo por nivel

| Nivel | Inicio | Desarrollo | Clímax |
| --- | --- | --- | --- |
| 1. Costa | Tutorial implícito: caminar, saltar, disparar. | Primeros acechadores y monedas. | Escupidor y guardián junto al portal. |
| 2. Selva | Salto entre plataformas y agua. | Escupidores en altura y un coloso. | Coloso + guardianes en el templo. |
| 3. Páramo | Plataformas estrechas y frío visual. | Guardianes y escupidores combinados. | Coloso en el santuario. |
| 4. Tatacoa | Desierto abierto y cactus. | Dos colosos y escupidores. | Ciudadela final con densidad máxima. |

### 7.3 Esquema JSON

Cada archivo de `niveles/` define:

```json
{
  "id": 1,
  "name": "Costa Pacífica",
  "subtitle": "Ruinas de Bahía Solano",
  "biome": "pacifico",
  "width": 2600,
  "height": 450,
  "ground_top": 388,
  "player_spawn": [120, 342],
  "companion_spawn": [84, 362],
  "goal_rect": [2510, 308, 48, 80],
  "palette": { "sky_top": [18, 128, 224] },
  "platforms": [[0, 388, 900, 62]],
  "crates": [[18, 344, 44, 44]],
  "bridges": [[900, 388, 60, 18]],
  "hazards": [[320, 400, 80, 30]],
  "checkpoints": [[900, 328]],
  "collectibles": [{"x": 240, "y": 260, "kind": "coin", "value": 25}],
  "enemies": [{"x": 540, "y": 358, "patrol": 70, "kind": "stalker"}]
}
```

`src/world/level_loader.py` valida y completa los campos, aplica valores por
defecto y limita los tipos de enemigo y coleccionable permitidos. Si un archivo
falta o está corrupto, el juego usa un nivel de respaldo en memoria.

### 7.4 Puntos de interés

- **Faros dorados:** curan un corazón y actualizan el punto de reaparición.
- **Portales de piedra:** arco ancestral con sillares, glifos, energía pulsante,
  arcos de luz y partículas ascendentes; al tocar su hitbox se completa el nivel.
- **Huecos:** si Dahiana cae, pierde un corazón y reaparece en el último punto
  de control.
- **Cajas:** sólidos que obligan a saltar o a buscar una ruta alternativa.

---

## 8. Mecánicas principales

### 8.1 Movimiento

| Parámetro | Valor | Archivo |
| --- | --- | --- |
| Velocidad máxima horizontal | 230 px/s | `src/entities/player.py` |
| Aceleración | 2600 px/s² | `src/entities/player.py` |
| Fricción | 3200 px/s² | `src/entities/player.py` |
| Velocidad de salto | 680 px/s | `src/entities/player.py` |
| Gravedad | 1900 px/s² | `src/systems/physics.py` |
| Velocidad máxima de caída | 980 px/s | `src/systems/physics.py` |
| Altura de la hitbox | 46 px | `src/entities/player.py` |

El movimiento usa aceleración y fricción para evitar cambios bruscos. El salto
solo se permite desde el suelo (`on_ground`), lo que impide el salto infinito.
Las colisiones se resuelven por ejes para no atascarse en esquinas.

### 8.2 Disparo

- **Daño:** 1 punto por proyectil.
- **Cadencia normal:** 0.22 s entre disparos.
- **Cadencia rápida:** 0.11 s durante 12 s al recoger un relámpago.
- **Velocidad del proyectil:** 640 px/s.
- **Vida del proyectil:** 1.5 s.
- **Colisión:** se destruye al impactar un sólido o un enemigo.

El proyectil sale desde la posición de la mano (`muzzle_position`) y respeta la
dirección (`facing`) de Dahiana.

### 8.3 Compañeros

- El compañero sigue a Dahiana a una distancia de 46 px.
- Salta automáticamente cuando detecta un obstáculo o un cambio de altura.
- La habilidad se activa con **E** y tiene un enfriamiento de **12 s**.
- **Apolo:** distrae a todos los enemigos 4 s; los enemigos dejan de moverse y
  muestran un signo de exclamación.
- **Luna:** otorga un escudo de 6 s que absorbe un golpe y otorga 0.6 s de
  invulnerabilidad al romperse.

### 8.4 Salud y daño

| Regla | Valor |
| --- | --- |
| Vida máxima | 5 corazones. |
| Daño por contacto | 1 corazón. |
| Daño por proyectil enemigo | 1 corazón. |
| Daño por peligro | 1 corazón. |
| Daño por caída al vacío | 1 corazón. |
| Invulnerabilidad tras golpe | 1.1 s. |
| Invulnerabilidad tras escudo roto | 0.6 s. |
| Retroceso | 260 px/s horizontal, -240 px/s vertical. |

Al llegar a 0 corazones, el estado pasa a `DEAD`, se guarda el puntaje y se
ofrece reintentar o consultar el Salón de la Fama.

### 8.5 Coleccionables

| Objeto | Efecto | Valor |
| --- | --- | --- |
| Moneda dorada | Suma puntaje y monedas. | 25 a 75 puntos según nivel. |
| Botiquín | Recupera 1 corazón. | — |
| Relámpago | Disparo rápido durante 12 s. | — |
| Faro dorado | Punto de control y +1 corazón. | — |

### 8.6 Estados del mundo

```text
SELECT → PLAYING → CLEARED → LEVEL_COMPLETE
                 ↘ DEAD
```

- **SELECT:** elección de compañero; el mundo aún no simula.
- **PLAYING:** simulación activa.
- **CLEARED:** todos los enemigos han caído; la simulación continúa y el portal
  sigue disponible.
- **LEVEL_COMPLETE:** Dahiana tocó el portal; se muestra el resumen.
- **DEAD:** salud agotada; se guarda el récord.

### 8.7 Física y colisiones

La física se implementa con `pygame.Rect` y un resolvedor por ejes:

1. Se aplica la gravedad y se limita la caída.
2. Se mueve el eje X y se corrige contra cada sólido, fijando la dirección antes
   del bucle para evitar teletransportes. Solo se resuelve como pared si el
   cuerpo ya se solapaba verticalmente y cruza el borde desde fuera; así,
   aterrizar sobre el borde de una plataforma mientras se avanza no empuja al
   personaje hasta el extremo opuesto del sólido.
3. Se mueve el eje Y y se detecta el suelo.
4. Se limita el cuerpo a los bordes del nivel.

El salto usa un **buffer de entrada** (0.14 s) y un **tiempo coyote** (0.10 s):
la pulsación se conserva si ocurre justo antes de aterrizar y todavía se puede
saltar poco después de abandonar una cornisa. Esto hace que el salto funcione
aunque se pulse a la vez que una tecla de movimiento.

La visibilidad de plataformas, enemigos y objetos se calcula en coordenadas de
pantalla (`rect.left - camera.x`), de modo que los elementos de la derecha del
nivel siguen dibujándose cuando la cámara avanza.

Esta decisión sustituye a Pymunk para mantener el comportamiento determinista,
las pruebas headless y el control total de la respuesta de colisión.

---

## 9. Controles

| Acción | Teclado principal | Alternativa | Contexto |
| --- | --- | --- | --- |
| Mover a la izquierda | `A` | `←` | Juego |
| Mover a la derecha | `D` | `→` | Juego |
| Saltar | `ESPACIO` | `W` o `↑` | Juego, desde el suelo o con margen de cornisa |
| Disparar | `J` | — | Juego, mantener para fuego continuo |
| Habilidad del compañero | `E` | — | Juego, enfriamiento 12 s |
| Pausar / continuar | `P` | — | Juego |
| Reiniciar nivel | `R` | — | Juego, pausa y derrota |
| Volver al menú | `ESC` | — | Juego y pantallas secundarias |
| Navegar menús | `↑` / `↓` o `W` / `S` | — | Menús |
| Elegir compañero | `←` / `→` o `A` / `D` | `1` / `2`; clic en la mitad deseada | Selección |
| Confirmar | `ENTER` | `ESPACIO` | Menús y overlays |
| Navegar niveles | `←` `→` `↑` `↓` | `A` `D` `W` `S` | Selector de nivel |
| Elegir nivel directo | `1` a `4` | — | Selector de nivel |

No se implementan controles táctiles ni gamepad en esta versión. La interfaz
muestra siempre la pista de teclas relevante para el contexto.

---

## 10. Combate y enemigos

### 10.1 Arma de Dahiana

El **bláster ancestral** dispara proyectiles de energía horizontales. Es un arma
de precisión media, sin munición limitada, pensada para que el jugador se
concentre en el posicionamiento y en el uso de la habilidad del compañero.

### 10.2 Tipos de enemigo

| Tipo | Nombre | Vida | Velocidad | Puntos | Comportamiento |
| --- | --- | --- | --- | --- | --- |
| `stalker` | Acechador | 2 | 58 px/s | 50 | Patrulla, gira en bordes y persigue por contacto. |
| `guard` | Guardián | 4 | 42 px/s | 90 | Más grande y resistente; patrulla y bloquea rutas. |
| `spitter` | Escupidor | 3 | 30 px/s | 120 | A distancia: se detiene y lanza orbes dirigidos cada 2 s si Dahiana está a ≤ 360 px. |
| `colossus` | Coloso | 8 | 36 px/s | 300 | Mini-jefe de nivel; mucha vida y daño por contacto. |

Todos los enemigos:

- Reciben daño de proyectiles y muestran un destello blanco de 0.12 s.
- Muestran una barra de vida sobre la cabeza cuando han recibido daño.
- Se disuelven en partículas púrpuras al morir.
- Pueden ser distraídos por Apolo durante 4 s.
- Caen al vacío y desaparecen si se salen del nivel.

### 10.3 Proyectiles enemigos

Los escupidores lanzan orbes arcano de 12 × 12 px a 230 px/s, con 3.6 s de vida.
El orbe se destruye al chocar con un sólido o al impactar a Dahiana.

### 10.4 Mini-jefes

Los **colosos** aparecen al final de los niveles 2, 3 y 4 (dos en el nivel 4).
No tienen una barra de jefe separada: su barra de vida sobre la cabeza y su
mayor resistencia los convierten en el pico de dificultad de cada bioma.

### 10.5 Fórmula de puntaje

```text
puntaje = monedas + enemigos derrotados + bonus de nivel
```

- Monedas: valor definido en el JSON (25 a 75 puntos).
- Enemigos: 50, 90, 120 o 300 puntos según el tipo.
- Bonus de nivel: **250 puntos** si se toca el portal con todos los enemigos
  derrotados.
- El puntaje se conserva entre niveles y se guarda al morir o al completar la
  campaña.

---

## 11. Progresión y dificultad

### 11.1 Curva de dificultad

| Nivel | Enemigos | Colosos | Escupidores | Complejidad |
| --- | --- | --- | --- | --- |
| 1. Costa | 5 | 0 | 1 | Baja: introducción de controles. |
| 2. Selva | 7 | 1 | 3 | Media: combate a distancia y plataformas. |
| 3. Páramo | 7 | 1 | 3 | Media-alta: precisión y altura. |
| 4. Tatacoa | 8 | 2 | 3 | Alta: densidad máxima y dos mini-jefes. |

La dificultad crece por **densidad y combinación de enemigos**, no por inflar
la salud del jugador ni por reducir sus recursos. La vida se conserva entre
niveles, lo que premia la eficiencia.

### 11.2 Progresión del jugador

- No hay árbol de habilidades ni mejoras permanentes.
- La progresión es horizontal: el jugador aprende patrones, mejora su tiempo y
  descubre rutas.
- La elección de compañero cambia el enfoque: Apolo para controlar grupos, Luna
  para sobrevivir a errores.
- Los récords persistentes dan un objetivo de rejugabilidad.

### 11.3 Guardado y récords

- Archivo: `data/scores.json`.
- Máximo: 10 registros.
- Orden: puntaje descendente y, en empate, menor tiempo.
- Campos: `score`, `time_seconds`, `level_reached`, `companion`, `outcome`,
  `date`.
- Momentos de guardado: derrota y victoria de campaña.
- Reinicio: descarta el botín del intento fallido y vuelve al estado inicial del
  nivel.

### 11.4 Condiciones de victoria y derrota

| Condición | Resultado |
| --- | --- |
| Tocar el portal del nivel 1–3 | `LEVEL_COMPLETE`; ENTER avanza. |
| Tocar el portal del nivel 4 | Victoria de campaña. |
| Perder los 5 corazones | `DEAD`; se guarda el récord. |
| Caer al vacío | −1 corazón y reaparición. |
| Salir con ESC | Vuelta al menú sin guardar. |

---

## 12. Interfaz y experiencia de usuario

### 12.1 HUD de partida

El HUD utiliza paneles compactos de cristal translúcido, bordes finos y mucho
espacio libre. Prioriza la lectura sin tapar personajes ni enemigos:

| Zona | Contenido |
| --- | --- |
| Superior izquierdo | `profile_dahiana.png` en círculo, nombre **DAHIANA** y 5 corazones. |
| Inferior izquierdo | Compañero con retrato, nombre, habilidad, estado y barra de enfriamiento. |
| Superior derecho | Calavera y enemigos restantes; moneda/puntaje y tiempo `MM:SS`. |
| Inferior central/derecho | Chips discretos de movimiento, salto, disparo, habilidad, pausa y menú. |
| Centro superior | Toast temporal con el nombre del nivel o la zona despejada. |

La antigua insignia “AVENTURA SIN LÍMITES” se retiró por completo. Los contadores
usan superficies pre-renderizadas y cachés de texto; las imágenes se cargan una
sola vez mediante `ui/assets.py`.

### 12.2 Pantallas

| Pantalla | Contenido | Navegación |
| --- | --- | --- |
| **Título** | Portada maestra a pantalla completa con olas animadas. | Cualquier tecla → menú. |
| **Menú principal** | Fondo oficial y botones de madera: JUGAR, NIVELES, PUNTAJES, AYUDA, CRÉDITOS, SALIR. | Teclado / ratón. |
| **Selección de compañero** | `apolo_luna.png` con paneles de habilidad y descripción. | ←→ / 1-2, ENTER o clic. |
| **Selector de nivel** | Cuatro tarjetas con miniaturas reales, enemigos y tesoros. | Flechas / WASD, 1-4, ENTER o clic. |
| **Ayuda** | Cinco paneles de controles reales. | ESC / ENTER / ESPACIO / VOLVER. |
| **Créditos** | Equipo, tecnologías y agradecimientos. | ESC / ENTER / ESPACIO / VOLVER. |
| **Puntajes** | Tabla de 10 récords con fecha y resultado; estado vacío ilustrado. | ESC / ENTER / ESPACIO / VOLVER. |
| **Juego** | HUD + mundo + overlays de pausa, derrota, nivel completado y victoria. | Ver controles. |

### 12.3 Overlays

| Overlay | Cuándo aparece | Acciones |
| --- | --- | --- |
| **PAUSA** | `P` durante la partida. | P continuar, R reiniciar, ESC menú. |
| **NIVEL COMPLETADO** | Al tocar el portal. | ENTER continuar, R reintentar, ESC menú. |
| **DERROTA** | Al quedarse sin corazones. | R reintentar, ENTER puntajes, ESC menú. |
| **CAMPAÑA COMPLETADA** | Al superar el nivel 4. | ENTER puntajes, R nueva partida, ESC menú. |

### 12.4 Feedback

- **Flotantes:** `+50`, `+1 VIDA`, `DISPARO RÁPIDO`, `PUNTO DE CONTROL`.
- **Partículas:** chispas al impactar, humo púrpura al derrotar, destellos al
  recoger objetos.
- **Parpadeo:** Dahiana parpadea durante la invulnerabilidad.
- **Escudo:** burbuja cian con puntos orbitando.
- **Habilidad de Apolo:** signo de exclamación y ondas ámbar sobre los enemigos.
- **Banner:** “ZONA DESPEJADA · AVANZA AL PORTAL” al eliminar a todos.
- **Portal:** energía pulsante, arcos de luz y partículas ascendentes.
- **Movimiento:** polvo de carrera y líneas de velocidad de Dahiana; estela
  pulsante y chispas del proyectil.
- **Ambiente:** deriva costera, hojas amazónicas, nieve de páramo y brasas de
  Tatacoa. Son efectos visuales, no cambian la simulación.

### 12.5 Accesibilidad y legibilidad

- Texto con sombra para contrastar sobre fondos ilustrados.
- Paneles semitransparentes oscuros detrás de la información crítica.
- Pistas de teclas siempre visibles en menús y HUD.
- Paletas de bioma con contraste entre el plano jugable y el fondo.
- Sin dependencia de audio para completar el juego.

### 12.6 Evidencia visual

| Pantalla | Captura |
| --- | --- |
| Título | ![Título](screenshots/01_titulo.png) |
| Menú principal | ![Menú](screenshots/02_menu_principal.png) |
| Selector de nivel | ![Niveles](screenshots/03_seleccion_nivel.png) |
| Puntajes | ![Puntajes](screenshots/04_puntajes.png) |
| Ayuda | ![Ayuda](screenshots/05_ayuda.png) |
| Créditos | ![Créditos](screenshots/06_creditos.png) |
| Selección de compañero | ![Compañero](screenshots/07_seleccion_companero.png) |
| Costa Pacífica | ![Costa](screenshots/08_gameplay_pacifico.png) |
| Pausa | ![Pausa](screenshots/09_pausa.png) |
| Nivel completado | ![Nivel](screenshots/10_nivel_completado.png) |
| Derrota | ![Derrota](screenshots/11_derrota.png) |
| Campaña completada | ![Campaña](screenshots/12_campana_completada.png) |
| Selva Amazónica | ![Selva](screenshots/13_gameplay_amazonas.png) |
| Páramo Andino | ![Páramo](screenshots/14_gameplay_paramo.png) |
| Desierto de La Tatacoa | ![Tatacoa](screenshots/15_gameplay_tatacoa.png) |
| Portal animado | ![Portal](screenshots/16_portal_animado.png) |
| Acción run-and-gun | ![Acción](screenshots/17_accion_run_gun.png) |

Las capturas se regeneran con:

```bash
py -3.13 tools/capture_screenshots.py
```

---

## 13. Dirección artística

### 13.1 Estilo oficial

**2D ilustrado / cartoon comercial**, con:

- Contornos de tinta oscura y grosor variable.
- Rellenos planos con 2 o 3 tonos por material (cel-shading suave).
- Luces cálidas y sombras frías para separar personajes del fondo.
- Siluetas expresivas y proporciones estilizadas.
- Animación por poses y rebotes moderados (*squash & stretch*).
- **Sin pixel art**, sin renders 3D y sin placeholders geométricos sin
  terminar.

La referencia maestra es `assets/images/tittle_screen.png`, que define la
portada, el HUD, los retratos, los personajes y la paleta tropical.

### 13.2 Arte procedural e imágenes integradas

Personajes, enemigos, plataformas y efectos se generan en tiempo de ejecución con
Pygame y los algoritmos propios de `src/systems/graphics.py`. Las escenas y el
selector de compañero sí integran las ilustraciones oficiales de `assets/images/`:

| Elemento | Técnica |
| --- | --- |
| Dahiana | Rectángulos redondeados, círculos, polígonos y Bézier para el cabello. |
| Apolo y Luna | Elipses, polígonos de orejas, hocico, cola y arnés/pañoleta. |
| Enemigos | Elipses, crestas triangulares, ojos, patas y cola. |
| Palmeras | Troncos con Bézier y hojas radiales. |
| Ruinas | Polígonos, arcos y glifos con líneas de Bresenham. |
| Frailejones | Tallo con Bézier y roseta de hojas. |
| Cactus | Rectángulos redondeados y espinas. |
| Rocas y mesetas | Polígonos irregulares con semilla determinista. |
| Olas | Máscara de agua sobre la portada y líneas animadas. |
| Partículas | Círculos y líneas con desvanecimiento. |

El dibujo se organiza en capas cacheadas para que el coste por fotograma sea
bajo. Cada nivel carga su fondo ilustrado una sola vez (con caché por ruta y
tamaño) y lo desplaza junto a la cámara; si la imagen falta, se usan las capas
procedurales de respaldo.

### 13.3 Paletas por bioma

| Bioma | Cielo | Acento | Plataforma |
| --- | --- | --- | --- |
| Costa | Azul claro → turquesa | Sol amarillo, verde tropical | Piedra clara con pasto |
| Selva | Verde profundo → esmeralda | Follaje lima, agua verde | Tierra y musgo |
| Páramo | Azul frío → gris claro | Nieve, flores amarillas | Roca gris con musgo |
| Tatacoa | Naranja → ocre | Rojo arcilla, cactus verde | Arenisca rojiza |

### 13.4 Animación

| Elemento | Animación |
| --- | --- |
| Dahiana | Caminar con oscilación de piernas, salto, caída, cabello y pañoleta con Bézier. |
| Apolo / Luna | Trote, salto, jadeo, cola y orejas. |
| Enemigos | Rebote, patrulla, destello de daño, barra de vida. |
| Escenarios | Olas, sol, hojas y partículas ambientales. |
| Interfaz | Pulso de selección, destellos y transiciones por fundido. |

### 13.5 Pipeline visual

`docs/SDD/visual-asset-pipeline.md` define la biblia de personajes, las reglas de
nomenclatura, los tamaños de celda y los prompts para producir spritesheets
ilustrados en una etapa futura. La Fase 004B integra los fondos de escenas,
`apolo_luna.png` y `profile_dahiana.png`; los personajes conservan su fallback
vectorial completo para que el juego nunca deje de funcionar por un asset ausente.

---

## 14. Diseño sonoro y música

### 14.1 Filosofía

El audio es **procedural y opcional**. Todos los efectos se sintetizan como
ondas WAV en `assets/sounds/` la primera vez que se ejecuta el juego. Si no hay
dispositivo de audio o se ejecuta en modo headless (`SDL_AUDIODRIVER=dummy`), el
sistema degrada en silencio sin afectar la simulación.

### 14.2 Efectos implementados

| Evento | Archivo | Diseño |
| --- | --- | --- |
| Salto | `sfx_jump.wav` | Barrido ascendente 240 → 620 Hz, 0.12 s. |
| Disparo | `sfx_shoot.wav` | Barrido descendente 760 → 190 Hz, 0.08 s. |
| Golpe | `sfx_hit.wav` | Barrido grave 190 → 82 Hz, 0.16 s. |
| Recoger objeto | `sfx_pickup.wav` | Acorde mayor (C-E-G), 0.16 s. |
| Habilidad | `sfx_ability.wav` | Acorde (A-C#-E), 0.24 s. |
| Nivel completado | `sfx_clear.wav` | Acorde ascendente de cuatro notas, 0.36 s. |

### 14.3 Música

La versión entregada no incluye música de fondo continua. La decisión prioriza
la claridad de los efectos y evita bucles que puedan fatigar en sesiones cortas.
La arquitectura de `src/systems/audio.py` permite añadir pistas sin cambiar la
lógica de juego. En [`docs/MUSICA.md`](MUSICA.md) se reúnen fuentes y pistas de
aventura libres de regalías (CC0, CC BY y Pixabay License), con notas de
atribución y criterios de mezcla para una futura integración.

### 14.4 Mezcla

- Frecuencia: 22 050 Hz.
- Formato: mono, 16 bits.
- Volumen: amplitudes entre 0.25 y 0.32 para evitar saturación.
- Reproducción mediante `pygame.mixer.Sound`.

---

## 15. Requisitos técnicos

### 15.1 Plataforma y dependencias

| Componente | Versión | Uso |
| --- | --- | --- |
| Python | 3.13.17 | Lenguaje y entorno de ejecución. |
| Pygame | 2.6.1 | Ventana, bucle, entrada, renderizado, mezcla de audio. |
| JSON (stdlib) | — | Niveles y récords. |
| `wave`, `array`, `math` | stdlib | Síntesis de audio y matemáticas. |
| `zipfile`, `xml` | stdlib | Generación del GDD en `.docx`. |

`requirements.txt` fija únicamente `pygame==2.6.1`. La versión final usa física
propia con `pygame.Rect` y no importa Pymunk ni cffi (ver ADR-012 y ADR-017).

### 15.2 Resolución y rendimiento

| Requisito | Valor |
| --- | --- |
| Resolución | 800 × 450 px. |
| Relación de aspecto | 16:9. |
| FPS objetivo | 60. |
| Paso máximo de simulación | 1/60 s. |
| Subpasos máximos por fotograma | 240. |
| Cámara | Suavizado con factor 7.0. |
| Dibujo de fondos | Imagen ilustrada cacheada por nivel; respaldo procedural por capas. |
| Texto | Superficies pre-renderizadas y cachés. |

### 15.3 Arquitectura de código

```text
src/
├── main.py                 # bucle principal y registro de escenas
├── entities/               # Player, Companion, Enemy, Projectile
├── scenes/                 # título, menú, niveles, juego, ayuda, créditos, puntajes
├── systems/                # física, cámara, gráficos, audio, partículas, puntajes
├── ui/                     # assets, componentes, texto, HUD y portada
└── world/                  # GameWorld, Level, cargador de niveles y fondos
```

| Módulo | Responsabilidad |
| --- | --- |
| `scenes/scene_manager.py` | Escena activa, transiciones por fundido y comandos. |
| `world/game_world.py` | Simulación, reglas, estados, campaña y dibujo del mundo. |
| `world/level.py` | Carga visual, fondo ilustrado, plataformas y meta. |
| `world/background.py` | Carga, escalado uniforme, caché y capas del fondo por nivel. |
| `world/level_loader.py` | Validación y normalización de `niveles/*.json`. |
| `entities/player.py` | Movimiento, salto, disparo, salud y dibujo de Dahiana. |
| `entities/companion.py` | Seguimiento, habilidades y perfiles de Apolo/Luna. |
| `entities/enemy.py` | Cuatro arquetipos, patrulla, ataque y dibujo. |
| `systems/graphics.py` | Bresenham, punto medio, Bézier y transformaciones 2D. |
| `systems/physics.py` | Gravedad y colisión AABB por ejes. |
| `systems/score_storage.py` | Persistencia y orden de récords. |
| `ui/assets.py` | Carga única, caché, escalado *cover*, retratos y fallbacks de pantalla. |
| `ui/components.py` | Paneles, botones, tarjetas de nivel e iconos reutilizables. |
| `ui/hud.py` | HUD limpio, retrato real, selector Apolo/Luna y overlays. |

### 15.4 Algoritmos gráficos propios (rúbrica IS623)

`src/systems/graphics.py` implementa manualmente:

1. **Línea de Bresenham:** `bresenham_line_points` y
   `draw_bresenham_line`, con aritmética entera y simetría en ambos sentidos.
2. **Circunferencia del punto medio:** `midpoint_circle_points` y
   `draw_midpoint_circle`, con ocho octantes simétricos.
3. **Bézier cuadrática y cúbica:** `quadratic_bezier`, `cubic_bezier` y
   `draw_bezier_curve`, usadas en cabello, lianas, hojas y tallos.
4. **Transformaciones afines 2D:** `transform_polygon_2d` con traslación,
   rotación y escalado mediante matrices, usada en polígonos y siluetas.

Estas funciones se usan en el arte final (no son demostraciones aisladas):
cabello de Dahiana, hojas de palmera, frailejones, lianas, partículas y varios
detalles de la interfaz.

### 15.5 Persistencia

- `niveles/level_01_pacifico.json` … `level_04_tatacoa.json`.
- `data/scores.json` con hasta 10 registros.
- Lectura tolerante a archivos corruptos o ausentes.
- Escritura atómica mediante archivo temporal y reemplazo.

### 15.6 Pruebas

| Suite | Contenido |
| --- | --- |
| `tests/test_gameplay.py` | 10 pruebas de la Fase 003: arranque, movimiento, salto, colisiones, disparo, compañeros, habilidades, enfriamiento, ESC y cierre. |
| `tests/test_campaign.py` | 13 pruebas: JSON de niveles, persistencia, campaña, selector, derrota/victoria, rasterización y regresión de física. |
| `tests/test_backgrounds.py` | 8 pruebas: carga de los cuatro fondos, respaldo procedural, orden de dibujo, visibilidad de cámara, aterrizaje en bordes y salto con W/↑. |
| `tests/test_interfaces.py` | 9 pruebas: recursos, caché, fallbacks, teclado/ratón, retrato, estado vacío, selector y VFX. |

Comando:

```bash
py -3.13 -m unittest discover -s tests -v
```

Resultado esperado: **40 pruebas OK**.

### 15.7 Ejecución headless

```bash
$env:SDL_VIDEODRIVER="dummy"
$env:SDL_AUDIODRIVER="dummy"
py -3.13 -m unittest discover -s tests -v
```

El juego y las capturas funcionan sin ventana visible, lo que facilita la
verificación automática y la generación de evidencia.

### 15.8 Estructura de entrega

```text
BARKBORN/
├── assets/            # portada, sonidos y recursos
├── data/              # scores.json
├── docs/              # GDD, SDD, capturas, guion de video
├── niveles/           # cuatro niveles JSON
├── specs/             # especificaciones SDD
├── src/               # código modular
├── tests/             # pruebas automatizadas
├── tools/             # capturas y generación del DOCX
├── README.md
└── requirements.txt
```

---

## 16. Alcance, riesgos y fuera de alcance

### 16.1 Alcance incluido

- Campaña completa de cuatro niveles con progresión y victoria final.
- Selección de compañero con habilidades distintas.
- Combate con cuatro tipos de enemigo y proyectiles.
- HUD ilustrado, menús, ayuda, créditos, selector de nivel y puntajes.
- Persistencia de récords en JSON.
- Arte procedural cartoon y audio sintetizado.
- Algoritmos de rasterización y transformación propios.
- Pruebas automatizadas y capturas de evidencia.
- GDD en Markdown y DOCX.

### 16.2 Fuera de alcance

- Multijugador local o en red.
- Controles táctiles o gamepad.
- Editor de niveles dentro del juego.
- Música continua y voces.
- Spritesheets ilustrados producidos con herramientas externas.
- Publicación en tiendas o compilación a ejecutable.
- Guardado de progreso de campaña a mitad de nivel.
- Logros, monedas virtuales o compras.

### 16.3 Riesgos y mitigaciones

| Riesgo | Impacto | Mitigación |
| --- | --- | --- |
| Arte procedural percibido como placeholder | Medio | Contornos, cel-shading, paletas ricas, animación y referencias visuales. |
| Diferencias entre equipos por versiones de SDL | Bajo | Versiones fijadas y ejecución headless documentada. |
| Pérdida de récords por archivo corrupto | Bajo | Lectura tolerante y escritura atómica. |
| Niveles difíciles de mantener | Medio | JSON validado y valores por defecto. |
| Falta de tiempo para sprites externos | Medio | Fallback vectorial completo y pipeline documentado. |
| Audio ausente en el equipo del evaluador | Bajo | Degradación silenciosa sin afectar el juego. |
| Colisiones en esquinas | Alto | Resolución por ejes y prueba de regresión. |

### 16.4 Decisiones clave

- **Pygame Rect en lugar de Pymunk:** control determinista y pruebas estables.
- **Niveles en JSON:** separar datos de código y facilitar ajustes.
- **Arte procedural:** garantizar que el juego funcione sin assets externos.
- **Puntajes en JSON:** persistencia simple, legible y versionable.
- **Interfaces ilustradas:** recursos oficiales y componentes reutilizables; HUD
  compacto y dinamismo limitado a presentación, sin cambiar reglas (ADR-020).
- **Campaña lineal:** alcance acotado y entregable en el tiempo disponible.

---

## 17. Plan de producción y entregables

### 17.1 Fases

| Fase | Objetivo | Estado |
| --- | --- | --- |
| 001 | Ventana, bucle y estructura del proyecto. | Completada |
| 002 | Portada, menú, ayuda y créditos. | Completada |
| 003 | Protagonista, compañeros, física y combate base. | Completada |
| 004 | Dirección artística, HUD ilustrado y pipeline visual. | Completada |
| 004B | Interfaces oficiales, componentes, selector Apolo/Luna, HUD y VFX. | Completada |
| 005 | Campaña de cuatro biomas, niveles JSON y persistencia. | Completada |
| 006 | Pruebas, capturas, GDD/DOCX, README y video. | Completada |

### 17.2 Entregables

| Entregable | Ruta | Estado |
| --- | --- | --- |
| Código fuente modular | `src/` | Listo |
| Cuatro niveles | `niveles/` | Listo |
| Récords persistentes | `data/scores.json` | Listo |
| Portada y sonidos | `assets/` | Listo |
| GDD Markdown | `docs/GDD.md` | Listo |
| GDD Word | `docs/GDD_BARKBORN.docx` | Generado con `tools/build_gdd_docx.py` |
| Capturas | `docs/screenshots/` | 17 imágenes |
| Guion del video | `docs/DEMO_VIDEO.md` | Listo |
| Pruebas | `tests/` | 40 pruebas OK |
| README | `README.md` | Listo |

### 17.3 Checklist de aceptación

- [x] El juego abre en una ventana de 800 × 450 con título `BARKBORN`.
- [x] Se puede jugar la campaña completa de principio a fin.
- [x] Los cuatro biomas tienen arte y paleta diferenciados.
- [x] La portada y el HUD respetan la referencia visual.
- [x] Apolo y Luna tienen habilidades funcionales y distintas.
- [x] Los enemigos patrullan, atacan y otorgan puntaje.
- [x] Los récords se guardan y se muestran en el Salón de la Fama.
- [x] El selector de nivel permite empezar en cualquier bioma.
- [x] La ayuda y los créditos son accesibles desde el menú.
- [x] Los algoritmos de Bresenham, punto medio, Bézier y matrices están
  implementados y se usan en el arte.
- [x] Las 40 pruebas automatizadas pasan.
- [x] Las 17 capturas de evidencia existen y se regeneran con un script.
- [x] El GDD está en Markdown y DOCX.

### 17.4 Mapeo con la rúbrica IS623

| Criterio de la rúbrica | Evidencia |
| --- | --- |
| Documento de diseño (GDD) | Este documento y `docs/GDD_BARKBORN.docx`. |
| Estructura modular y `/src` | `src/entities`, `src/scenes`, `src/systems`, `src/ui`, `src/world`. |
| Recursos en `/assets` | Portada y efectos WAV. |
| Niveles en `/niveles` | Cuatro JSON validados. |
| Datos persistentes en `/data` | `data/scores.json`. |
| Menús, ayuda, créditos y puntajes | Escenas dedicadas y capturas 02–06. |
| Rasterización manual | `graphics.py` y pruebas de Bresenham, círculo y Bézier. |
| Transformaciones 2D | `transform_polygon_2d` y prueba de escalado/rotación. |
| Animación | Cabello, olas, enemigos, partículas y HUD. |
| Jugabilidad completa | Campaña, combate, compañeros y victoria/derrota. |
| Evidencia | Capturas, pruebas y video demostrativo. |

### 17.5 Guion del video

El guion detallado, con tiempos, tomas y texto sugerido, está en
[`docs/DEMO_VIDEO.md`](DEMO_VIDEO.md). La estructura recomendada es:

1. Portada y menú (0:00–0:20).
2. Selección de compañero y primer nivel (0:20–1:10).
3. Combate, habilidad y coleccionables (1:10–2:10).
4. Recorrido por los cuatro biomas (2:10–3:10).
5. Pausa, derrota, nivel completado y victoria (3:10–3:50).
6. Puntajes, ayuda, créditos y cierre técnico (3:50–4:30).

### 17.6 Créditos

- **Diseño y programación:** Daniel Alberto Trujillo Franco y equipo BARKBORN.
- **Motor:** Python 3.13.17 y Pygame 2.6.1.
- **Institución:** Universidad Tecnológica de Pereira — IS623 Computación
  Gráfica.
- **Agradecimientos:** CRIE y a las personas que acompañaron el desarrollo.

---

*Fin del documento.*
