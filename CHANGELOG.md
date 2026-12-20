# Cambios · Changelog

## 2.1.2

- **ES ·** **Efectos de escena a pantalla completa (`scripts/escena-fx.mjs`) y `Auto-escena`:** al cruzar una escotilla, encender/apagar la luz, revelar una trampa o activarla desde el Panel del Tambor, la **escena principal de Foundry** cambia automáticamente (con fundido a negro y sonido de volante/escotilla, fogonazo fluorescente al encender la luz, barrido rojo de 11 s en letargo, sacudida en cada pulso y animación + sonido a pantalla completa al disparar cada trampa) sincronizado para todos los clientes por socket (`socket: true`).
- **ES ·** **Panel del Tambor rediseñado sin solapes:** eliminado el ancho fijo de `1.9rem` que chafaba los botones, corregido el icono `fa-clapperboard`, celdas cuadradas de 60 px en el mapa 3×3×3 con filas superior/central/inferior limpias y botón `Escena` + etiqueta `LIVE` para cambiar la escena principal entre grupos separados con un clic.
- **EN ·** **Full-screen scene FX (`scripts/escena-fx.mjs`) and `Auto-scene`:** moving through a hatch, toggling lights, revealing or triggering a trap from the Drum Panel now automatically updates the **main Foundry scene** (fade-to-black + wheel/hatch audio, fluorescent flicker-on flash, 11 s red sweep in lethargy, pulse shake, and full-screen visual + audio trap sequences) synced to all clients via socket (`socket: true`).
- **EN ·** **Drum Panel layout fixed with zero overlap:** removed the fixed `1.9rem` button width that squashed toolbar buttons, replaced missing icon with `fa-clapperboard`, enlarged 3×3×3 map cells to crisp 60 px tiles with clean top/middle/bottom rows, and added `LIVE` indicator + `Scene` button to switch the main canvas between split groups in one click.

## 2.1.1

- **ES ·** **Ánimo `caido` configurado en `MR- Dirección`:** añadido `settings.moods` (incluyendo `caido` / `bed-pulse`) en `content/direccion-es.json` y `content/direccion-en.json`, y migración automática en `scripts/main.mjs` para añadir `caido` al ajuste global `mr-direccion.global.moods` en mundos ya creados.
- **ES ·** **Mejora gráfica del Panel del Tambor y control de grupos separados:** barra de progreso LED en el reloj de pulsos, tira de navegación rápida por grupo (`A`, `B`, `C`…) con salto suave y resaltado, franjas de peligro diagonales para trampas ocultas en el mapa 3×3×3, pulso luminoso en trampas activas y etiquetas cortas en puertas exteriores (`FOSO`, `CTRL`, `SELL.`, `POZO`, `MURO`).
- **EN ·** **`caido` (Downed) mood wired into `MR- Dirección`:** declared `settings.moods` (including `caido` / `bed-pulse`) in `content/direccion-es.json` and `content/direccion-en.json`, plus auto-migration in `scripts/main.mjs` to append `caido` into `mr-direccion.global.moods` on existing worlds.
- **EN ·** **Drum panel and split-group visual upgrade:** LED countdown progress bar on the pulse clock, clickable group summary strip (`A`, `B`, `C`…) with smooth jump-and-highlight, diagonal hazard stripes for hidden traps on the 3×3×3 map, pulsing glow on active traps and short tags on exterior doors (`PIT`, `CTRL`, `WELD`, `SUMP`, `WALL`).

## 2.1.0

- **ES ·** **Ánimos en los tokens (`MR- Dirección`):** 45 variantes nuevas (`tools/animos.py`) para los 4 pregenerados y 5 espejos/PNJ clave (`iria`, `dario`, `celia`, `bruno`, `marcos`, `nadia`, `ocho`, `tomi`, `ventura`): `asustado`, `combate`, `investigacion`, `herido` y el nuevo ánimo **`caido`** (inconsciente/tendido en el suelo). Integradas en `flags.mr-direccion.moods` y en `content/animos.json`, con sincronización automática para mundos ya importados.
- **ES ·** **Trampas ocultas, grupos separados y diagrama 3×3×3 en tiempo real:** las salas trampa ahora se muestran como cubículos vacíos ante los jugadores hasta que el Guardián las revele o las active (en el visor, al asomarse y al proyectar en escena). El panel del Tambor asigna insignia y color a cada grupo separado (`A`, `B`, `C`…), añade controles de **Revelar/Ocultar**, **Vista real GM** y **Proyectar en escena** cubículo a cubículo, y abre por defecto el **diagrama interactivo 3×3×3** con el estado secreto de cada celda, orientación de rejilla, víveres y grupos (actualizado en directo en las 6 direcciones).
- **EN ·** **Character token moods (`MR- Dirección`):** 45 new mood variants (`tools/animos.py`) for the 4 pregens and 5 key mirrors/NPCs (`iria`, `dario`, `celia`, `bruno`, `marcos`, `nadia`, `ocho`, `tomi`, `ventura`): `asustado`, `combate`, `investigacion`, `herido` and the new **`caido`** (downed/unconscious) mood, wired into `flags.mr-direccion.moods` and `content/animos.json` with auto-sync for existing worlds.
- **EN ·** **Hidden traps, split groups and live 3×3×3 cube diagram:** trap rooms now appear as empty cubes to players until the Warden reveals or triggers them (in the viewer, peek preview and scene projection). The Drum panel assigns badges and colors to each split group (`A`, `B`, `C`…), adds **Reveal/Hide**, **GM real view** and **Project to scene** controls cube by cube, and opens the **interactive 3×3×3 cube diagram** by default showing secret cell states, grating orientation, supply crates and active groups live in all 6 directions.

## 2.0.6

- **ES ·** Sellada la pared de rejilla en `celia` (respirador): eliminada la vista de caverna/maquinaria exterior para que las 16 salas del Tambor sean cubículos 100 % herméticos (sin visión del exterior).
- **EN ·** Sealed the grating wall in `celia` (respirator): removed the exterior cavern/machinery view so all 16 Drum rooms are 100% sealed cubes with no view outside.

## 2.0.5

- **ES ·** **Ilustraciones de escenas y salas del Tambor rehechas (fieles al texto):** regeneradas 10 salas del Tambor (`asientos`, `iria`, `dario`, `bruno`, `ocho`, `expediente`, `tecnico`, `celia`, `arnau`, `antesala`) rompiendo la plantilla frontal de 3 escotillas para que cada puerta muestre exactamente lo que ven los personajes al entrar (9 asientos 3×3 con placa y escotillas soldadas, escotilla `LAGO` cerrándose con la mano, dos mirillas y pistola encintada centrada, panel con 3 interruptores + `41.300` + letra `C`, banda horizontal mecánica de prensa hidráulica sin garras, sala seca con consola de 3 CRT y pantalla del muelle, técnico en mono gris con acreditación y rayas de uñas, rejilla con dos anclajes y respirador en medio, soldador sin manta con cuaderno verde y flechas de tiza/`MIENTE`, luz blanca entrando por las juntas del techo). Retocadas `12-control` (abogada Quirós en la pantalla central y pantalla del rincón con lanzadera y `04:00`) y `14-muelle` (remolcador de servicio pequeño y feo con luz parpadeando). Actualizadas las escenas `20-tambor-1` y `21-tambor-2`, ambos PDF y el paquete del módulo.
- **EN ·** **Scene and Drum room artwork redone (faithful to the text):** regenerated 10 Drum rooms (`asientos`, `iria`, `dario`, `bruno`, `ocho`, `expediente`, `tecnico`, `celia`, `arnau`, `antesala`), breaking the identical 3-hatch template so each door shows exactly what characters see on entry (9 seats 3×3 with brass plaque and welded hatches, `LAGO` hatch closing with a hand, two peepholes and taped pistol centered, control panel with 3 switches + `41.300` + `C`, horizontal hydraulic-press scrape band with no claw marks, dry hub room with 3-CRT console and dock screen, technician in grey coverall with badge and fingernail scratches, grating wall with two anchor stations and respirator between them, welder without blanket with green notebook and chalk arrows/`MIENTE`, white light pouring through ceiling seams). Edited `12-control` (lawyer Quirós on main screen and corner monitor with shuttle and `04:00`) and `14-muelle` (small ugly service tug with blinking beacon). Updated `20-tambor-1` and `21-tambor-2`, both PDFs and the module package.

## 2.0.4

- **ES ·** **Revisión narrativa y de causalidad:** aclarado por qué Bruno conserva el sobre y Nadia su móvil al 9 % tras la requisa; por qué Quirós metió a Ocho (destruirlo en la sala C) y por qué el humo y la culpa taparon el código de Celia; dosificadas las señales de Marcos en la apertura y qué hace si lo atan en la Sesión 1; papel real de Pilar (papel doblado con la fecha y «V.») y causa de la inundación en el respirador; alternativa en la grabación de Elena si no están Darío ni Ventura; escena partida en `A · Grabar` si alguien se niega; cuenta exacta de «once presos» aparte de Toño Ruiz; guía de recorte para una sesión (3–4 h); apertura de Sesión 2 sin cifra fija de minutos; marcadores (TOC) en ambos PDF y `content/direccion-*.json` sincronizados a `2.0.4`.
- **EN ·** **Narrative and causality revision:** clarifies why Bruno keeps his envelope and Nadia keeps her phone at 9% after the confiscation; why Quirós put Ocho in (to destroy him in room C) and why smoke and guilt buried Celia's code; paces Marcos's tells in the opening and how he plays if tied up in Session 1; gives Pilar real weight (folded slip with the date and "V.") and causes the respirator flooding; handles Elena's recording when neither Darío nor Ventura is present; adds the split scene in `A · Record` when someone refuses; clarifies "eleven prisoners" apart from Toño Ruiz; adds a one-session (3–4 h) cut guide; removes the fixed three-minute figure from Session 2's opening read-aloud; adds PDF bookmarks (TOC) to both books and syncs `content/direccion-*.json` to `2.0.4`.

## 2.0.3

- **ES ·** **Primer plano sin cortes:** al mover una ficha o cambiar de ánimo, la elevación de los pies se ajusta cuando acaba la animación, en vez de cortarla. El fundido de *MR- Dirección* (0.18.3) entre ánimos y el desplazamiento de las fichas se ven ahora enteros. Probado en v13 y v14.
- **EN ·** **Foreground without cuts:** when a token moves or changes mood, its feet elevation is adjusted once the animation ends instead of cutting it short. *MR- Dirección*'s mood crossfade (0.18.3) and token movement now play in full. Tested on v13 and v14.

## 2.0.2

- **ES ·** Cierre y reanudación que conservan las decisiones de la primera sesión, un desenlace que respeta la supervivencia de los PNJ y las pruebas obtenidas, y un cruce del Foso que se ajusta a la duración del pulso. Diarios y libros ES/EN sincronizados; sin cambios en el panel o el visor.
- **EN ·** Closing and resuming session one now respect the group's choices; the finale uses the NPCs and evidence that actually made it there; the Pit crossing scales with pulse length. ES/EN journals and books are in sync; the panel and viewer are unchanged.

## 2.0.1

- **ES ·** Las salas del Tambor, nuevas: una ilustración por cubículo en lugar de los renders de Blender (16 salas, con su versión en letargo). El visor enseña la misma imagen entres por donde entres. Las escenas «El Tambor» llevan las nuevas de fondo.
- **EN ·** New Drum rooms: one illustration per cell instead of the Blender renders (16 rooms, each with its lethargy version). The viewer shows the same picture whichever hatch you came in through. The «Drum» scenes use the new ones as backgrounds.

## 2.0.0

**ES ·** Aventura nueva, que sustituye a la 1.0.0. Dos sesiones para Mothership 1.ª edición. Despertáis atados a los asientos del bote salvavidas 2 del Santa Bárbara, dentro del Tambor, un cilindro de salas que gira cada pocos minutos. Hace seis años salisteis vivos de aquel bote y treinta y una personas no; el lunes declaráis.
- **El Tambor**:
  - panel del Guardián con reloj de pulsos, quién está en cada sala, asomarse y cruzar escotillas, víveres y hambre, estado de cada sala y aviso cuando una pieza de la verdad se queda con una sola persona viva;
  - **visor para cada jugador** con su sala en 3D vista desde la escotilla por la que entró: barrido rojo del letargo, luz, cuatro trampas y sacudida en cada pulso;
  - cada preso oye los golpes de su altura.
- **Cuatro pregenerados y cinco de recambio**, fichas de Mothership completas con sus habilidades y su hoja, y los PNJ con retrato y figura.
- **Nueve escenas**, **ocho ayudas** como imagen, **voces** de la Voz y la grabación de Elena, banda sonora (Scott Buckley y Kevin MacLeod), efectos y ambientes hechos de grabaciones reales.
- **MR- Dirección**: cada escena con su música, ambiente, avisos y voces, figuras, ayudas y lectura; reloj *Cuenta atrás de la lanzadera*; hitos.
- Libro en PDF, portada del mundo y del módulo nuevas.

**EN ·** A new adventure, replacing 1.0.0. Two sessions for Mothership 1st edition. You wake up strapped into the seats of the Santa Bárbara's lifeboat 2, inside the Drum, a cylinder of rooms that turns every few minutes. Six years ago you got out of that boat alive and thirty-one people didn't; on Monday you testify.
- **The Drum**:
  - a Warden's panel with the pulse clock, who is in each room, peeking and crossing through hatches, supplies and hunger, each room's state, and a warning when a piece of the truth is left with only one living person;
  - **a viewer for each player** showing their room in 3D from the hatch they came in through: the red sweep of lethargy, light, four traps and a shake on every pulse;
  - each prisoner hears the knocks from their own height.
- **Four pregenerated characters and five spares**, full Mothership sheets with their skills and character sheet, and the NPCs with portrait and figure.
- **Nine scenes**, **eight handouts** as images, **voices** for the Voice and Elena's recording, a soundtrack (Scott Buckley and Kevin MacLeod), effects and ambiences made from real recordings.
- **MR- Dirección**: every scene with its music, ambience, cues and voices, figures, handouts and reading; a *Shuttle countdown* clock; milestones.
- New PDF book, world cover and module cover.

## 1.0.0

**ES ·** Primera versión. Aventura completa de una sesión para Mothership 1.ª edición, en español e inglés: la tripulación despierta presa en la Tolva y cada módulo trae una elección que cuesta. Diez escenas ilustradas (con primer plano en el puesto de guardia), once personajes con retrato y figura en fichas de criatura de mosh, seis ayudas, fichas de evaluación para rellenar en mesa, banda sonora con ambientes y efectos de estación, y paquete de MR- Dirección (música, efectos, figuras, ayudas y lectura por escena; relojes *Ciclo de reacoplamiento* y *Presión*; hitos). Libro en PDF listo para imprimir, piel de fichas y tiradas de mosh con modo claro y oscuro, y portada del mundo.

**EN ·** First release. A complete one-session adventure for Mothership 1st edition, in Spanish and English: the crew wake up as prisoners in the Hopper and every module brings a choice that costs. Ten illustrated scenes (with foreground depth in the guard post), eleven characters with portrait and figure on mosh creature sheets, six handouts, evaluation records to fill in during play, a soundtrack with station ambiences and effects, and an MR- Dirección pack (music, effects, figures, handouts and reading per scene; *Re-docking cycle* and *Pressure* clocks; milestones). Print-ready PDF book, mosh sheet and roll skin with light and dark modes, and a world cover.
