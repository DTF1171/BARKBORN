# Música libre de regalías para BARKBORN

Esta nota reúne opciones de música **gratuita y legal** para acompañar la
campaña. Ninguna pista se ha incluido todavía en el repositorio: la selección
final debe descargarse, verificarse y acreditarse según su licencia.

> **Regla de oro:** una licencia “royalty-free” no siempre significa “sin
> atribución”. Antes de descargar, guarda una captura de la ficha del recurso y
> anota la licencia exacta (CC0, CC BY 3.0, CC BY 4.0, Pixabay License, etc.).
> Si la licencia exige crédito, inclúyelo en `docs/CREDITOS_MUSICA.md` y en la
> pantalla de créditos del juego.

## 1. Recomendación rápida por nivel

| Nivel | Ambiente | Instrumentación sugerida | Referencias de búsqueda |
| --- | --- | --- | --- |
| Costa Pacífica | Aventura luminosa, playa y ruinas | Guitarra acústica, marimba, flautas suaves, percusión ligera | “adventure”, “tropical”, “island”, “exploration” |
| Selva Amazónica | Misterio verde y descubrimiento | Percusión tribal, flautas de pan, cuerdas graves, ambiente de selva | “jungle”, “tribal”, “rainforest”, “ancient temple” |
| Páramo Andino | Aire frío, altura y espiritualidad | Quena/flauta andina, cuerdas, coros lejanos, viento | “andean”, “mountain”, “mystic”, “highlands” |
| Desierto de La Tatacoa | Tensión, calor y desafío final | Percusión seca, metales, cuerdas tensas, drones | “desert”, “epic”, “final boss”, “western adventure” |

Para el menú y la pantalla de título conviene un tema más amplio y heroico, con
una melodía fácil de recordar. Para pausa y derrota, una versión lenta o
ambiental del tema principal.

## 2. Fuentes recomendadas

### 2.1 Kevin MacLeod — Incompetech

- **Sitio:** <https://incompetech.com/music/royalty-free/>
- **Licencia habitual:** Creative Commons Atribución 4.0 (CC BY 4.0).
- **Costo:** gratuito; requiere crédito visible.
- **Pistas con carácter de aventura:** *Adventure*, *Heroic Age*, *Folk Round*,
  *Pippin the Hunchback*, *The Descent*, *Achaidh Cheide*, *Celtic Impulse*.
- **Ventaja:** catálogo enorme, estable y muy usado en proyectos estudiantiles.
- **Crédito sugerido:**
  > “Adventure” — Kevin MacLeod (incompetech.com). Licensed under Creative
  > Commons: By Attribution 4.0 — https://creativecommons.org/licenses/by/4.0/

### 2.2 Alexander Nakarada — SerpentSound Studios

- **Sitio:** <https://www.serpentsoundstudios.com/>
- **Licencia habitual:** CC BY 4.0.
- **Estilo:** orquestal, folk y aventura cinematográfica; muy cercano al tono
  de la campaña.
- **Pistas para explorar:** *Adventure*, *Journey*, *Village*, *Forest Walk*.
- **Ventaja:** buena calidad de mezcla y variedad de ambientes.

### 2.3 Matthew Pablo

- **Sitio:** <https://opengameart.org/users/matthew-pablo>
- **Licencia habitual:** CC BY 3.0 (algunas piezas tienen licencias propias).
- **Pistas conocidas:** *Heroic Adventure*, *Dark Winds*, *Journey to the East*.
- **Ventaja:** música orquestal/epica pensada para videojuegos.

### 2.4 OpenGameArt.org

- **Sitio:** <https://opengameart.org/art-search-advanced?field_art_type_tid%5B%5D=12>
- **Licencias:** cada recurso indica la suya; abundan **CC0** y **CC BY 3.0/4.0**.
- **Cómo buscar:** filtra por *Audio* → *Music* y por licencia **CC0** si no
  quieres obligación de crédito.
- **Colecciones útiles:** paquetes de música retro de Juhani Junkala, temas de
  aventura de Zane Little Music y packs de fantasía de varios autores.
- **Ventaja:** recursos creados específicamente para juegos.
- **Precaución:** la licencia puede variar incluso dentro de un mismo pack;
  revisa la ficha de cada pista.

### 2.5 Pixabay Music

- **Sitio:** <https://pixabay.com/music/>
- **Licencia:** Pixabay Content License (uso gratuito, incluido comercial, sin
  atribución obligatoria en la mayoría de los casos).
- **Ventaja:** descarga directa y búsqueda por ambiente (“adventure”, “epic”,
  “jungle”, “desert”).
- **Precaución:** verifica la ficha de la pista y evita contenido marcado como
  *Sponsored* o con condiciones especiales.

### 2.6 Free Music Archive

- **Sitio:** <https://freemusicarchive.org/>
- **Licencias:** CC0, CC BY, CC BY-SA y otras; cada pista lo indica.
- **Ventaja:** mucha música acústica y folk con sabor latinoamericano.
- **Precaución:** algunas licencias *share-alike* obligan a licenciar la obra
  derivada de la misma forma; para un videojuego suele ser más simple usar
  CC0 o CC BY.

### 2.7 Scott Buckley

- **Sitio:** <https://www.scottbuckley.com.au/library/>
- **Licencia habitual:** CC BY 4.0.
- **Estilo:** cinematográfico, emotivo y épico.
- **Ventaja:** muy buena opción para el tema de campaña y el desierto final.

## 3. Opciones sin atribución (CC0 o equivalentes)

Si prefieres no mostrar créditos de música:

1. **OpenGameArt con filtro CC0** — descarga solo recursos cuya ficha diga
   *CC0 1.0 Universal*.
2. **Pixabay Music** — revisa que la pista no exija atribución.
3. **Kenney.nl (audio)** — sus packs son CC0, aunque son más efectos y jingles
   que bandas sonoras completas.
4. **Juhani Junkala (OpenGameArt)** — packs retro declarados CC0.

Aun así, conserva el archivo de licencia y el enlace original. La trazabilidad
es parte de la entrega.

## 4. Cómo integrarla cuando elijas una pista

1. Crea `assets/sounds/music/`.
2. Guarda la pista en **OGG Vorbis** (recomendado por tamaño y bucle) o MP3.
3. Añade un manifiesto, por ejemplo `assets/sounds/music/LICENSES.md`, con
   título, autor, URL, licencia y texto de atribución.
4. Carga la música con `pygame.mixer.music.load(...)`, reproduce en bucle con
   `play(loops=-1)` y baja el volumen respecto a los efectos (por ejemplo,
   música al 35 % y efectos al 70 %).
5. Si se cambia de nivel, usa `fadeout(400)` y `fade_ms`/`play` para evitar
   cortes bruscos.
6. Añade una opción de silencio o volumen en el menú si el tiempo lo permite.

## 5. Criterios de selección para BARKBORN

- **Duración:** 1:30–3:00 por tema, con bucle limpio.
- **Formato:** OGG/MP3 sin metadatos pesados; evitar WAV largos.
- **Mezcla:** que no enmascare los efectos de salto, disparo y recogida.
- **Tono:** aventura optimista, con momentos de misterio; evitar música con
  voces inteligibles que compitan con los textos del HUD.
- **Coherencia:** un instrumento guía (flauta, guitarra o cuerdas) que se repita
  en los cuatro niveles para dar identidad a la campaña.

## 6. Registro de atribuciones (plantilla)

| Pista | Autor | Fuente | Licencia | Uso | Atribución |
| --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |

> **Nota:** las licencias y catálogos pueden cambiar. Verifica siempre la ficha
> del recurso en el momento de la descarga y conserva una copia de la licencia
> junto al archivo de audio.
