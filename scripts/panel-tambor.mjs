// Panel del Tambor (solo Guardián): el reloj de pulsos, quién está en qué sala, asomarse y cruzar por cada escotilla,
// los víveres y el hambre. Los presos solo oyen: a cada uno le llegan los golpes de su altura y el siseo de su pared.
// El modelo es scripts/tambor.mjs. Lleva el reloj el Guardián activo; la pausa de Foundry lo para.
import { Tambor, PUERTAS, SALAS, PLANTAS, giranEn, DESPERTAR } from "./tambor.mjs";
import { ConMemoria } from "./memoria.mjs";
import { abrirVisor, refrescarVisor, tipoDe, estadoDe } from "./visor-tambor.mjs";

const ID = "mr-esclusas-de-nadie";
const SND = `modules/${ID}/assets/sonido/tambor`;
const t = (k, d) => (d ? game.i18n.format(`MRE.Tambor.${k}`, d) : game.i18n.localize(`MRE.Tambor.${k}`));
const esc = (s) => foundry.utils.escapeHTML(String(s));
const AVISO_MS = 15000;                                   // el trinquete suena 15 s antes del pulso
const HAMBRE = 10;                                        // pulsos sin comer antes de que cueste Estrés
const FLECHA = ["↑", "→", "↓", "←"];
const PINTADO = { "03": "LAGO", "05": "FUENTES", "21": "SAINZ" };   // apellido pintado en la escotilla de su sala (P25, P26)
const LETRA = { "21>22": "C", "22>21": "C" };                       // la escotilla C del panel de Bruno (BIBLIA §11)

// ---------- estado (ajuste del mundo) ----------
const VACIO = { pulso: 0, enMarcha: false, pos: {}, visto: {}, cogidos: [], comio: {}, entrada: {}, estados: {}, asomo: {} };
const ESTADOS = { letargo: "fa-wave-square", luz: "fa-lightbulb", trampa: "fa-skull-crossbones" };
export const estado = () => ({ ...foundry.utils.deepClone(VACIO), ...foundry.utils.deepClone(game.settings.get(ID, "tambor") ?? {}) });
const guardar = (e) => game.settings.set(ID, "tambor", e);
const grupos = (e) => Object.entries(e.pos).reduce((g, [a, s]) => ((g[s] ??= []).push(a), g), {});
const nombre = (a) => game.actors.get(a)?.name ?? "?";
const nombreSala = (sid) => (game.i18n.has(`MRE.Tambor.Sala.${sid}`) ? t(`Sala.${sid}`) : t("Sala.vacia", { sid }));
const planta = (z) => t(`Planta.${z}`);
const viveresAqui = (e, tb, sid) => Object.entries(tb.viveres()).find(([z, s]) => s === sid && !e.cogidos.includes(`${z}:${tb.giros[z]}`));

// ---------- sonido: a cada preso, lo suyo ----------
const duenos = (actores) => game.users.filter((u) => !u.isGM && u.active && actores.some((a) => game.actors.get(a)?.testUserPermission(u, "OWNER"))).map((u) => u.id);
function emitir(src, usuarios, retraso = 0) {
  if (!usuarios.length) return;
  setTimeout(() => game.socket.emit("playAudio", { src, volume: 0.9, loop: false, channel: "interface" }, { recipients: usuarios }), retraso);
}
const local = (src, retraso = 0) => setTimeout(() => foundry.audio.AudioHelper.play({ src, volume: 0.8 }, false), retraso);

// ---------- el reloj ----------
const claveReloj = () => `${ID}.reloj.${game.world.id}`;
const reloj = { acumulado: 0, avisado: false, ultimo: Date.now(), tics: 0 };
const periodo = () => game.settings.get(ID, "minutosPulso") * 60000;
const soyReloj = () => game.user === game.users.activeGM;

function tic() {
  const ahora = Date.now(), dt = Math.min(ahora - reloj.ultimo, 5000);
  reloj.ultimo = ahora;
  if (!soyReloj() || !estado().enMarcha || game.paused) return;
  reloj.acumulado += dt;
  if (!reloj.avisado && reloj.acumulado >= periodo() - AVISO_MS) avisar();
  if (reloj.acumulado >= periodo()) latir();
  if (++reloj.tics % 5 === 0) localStorage.setItem(claveReloj(), String(reloj.acumulado));
  panel?.rendered && panel.marcarReloj();
}

function avisar() {
  reloj.avisado = true;
  foundry.audio.AudioHelper.play({ src: `${SND}/trinquete.ogg`, volume: 0.8 }, true);
  panel?.rendered && panel.render();
}

/** Un pulso: gira lo que toque, suena a cada uno lo suyo, salen víveres y el Guardián recibe el parte. */
export async function latir() {
  reloj.acumulado = 0; reloj.avisado = false; localStorage.setItem(claveReloj(), "0");
  const e = estado();
  e.pulso += 1;
  e.asomo = {};                                           // lo asomado vale hasta el pulso: la sala de al lado ya es otra
  const tb = new Tambor(e.pulso), giran = giranEn(e.pulso), proximas = giranEn(e.pulso + 1), g = grupos(e);
  const partes = [];
  for (const [sala, gente] of Object.entries(g)) {
    const p = tb.percibir(sala), oyen = duenos(gente);
    p.golpes.forEach((x, i) => emitir(`${SND}/golpe-${x.tono}-${x.donde}.ogg`, oyen, i * 700));
    partes.push(`<p><strong>${gente.map((a) => esc(nombre(a))).join(", ")}</strong> · ${esc(nombreSala(sala))}: ${esc(percepcion(p))}</p>`);
  }
  giran.forEach((z, i) => local(`${SND}/golpe-${PLANTAS[z].tono}-alrededor.ogg`, i * 700));
  for (const z of proximas) if (g[`${z}E`]) emitir(`${SND}/siseo.ogg`, duenos(g[`${z}E`]), 3500);
  await guardar(e);

  const nuevos = giran.map((z) => `${planta(z)} → ${esc(nombreSala(tb.viveres()[z]))}`).join(" · ");
  const hambre = Object.keys(e.pos).filter((a) => e.pulso - (e.comio[a] ?? 0) >= HAMBRE).map((a) => esc(nombre(a)));
  await ChatMessage.create({
    speaker: { alias: t("Titulo") }, whisper: game.users.filter((u) => u.isGM).map((u) => u.id),
    content: `<div class="mre-tambor-parte"><h3>${t("Parte.Pulso", { n: e.pulso, golpes: giran.map((z) => t(`Tono.${PLANTAS[z].tono}`)).join(" + ") })}</h3>
      ${partes.join("")}<p>${t("Parte.Viveres", { lista: nuevos })}</p>
      ${proximas.length ? `<p>${t("Parte.Caliente", { lista: proximas.map(planta).join(", ") })}</p>` : ""}
      ${hambre.length ? `<p>${t("Parte.Hambre", { lista: hambre.join(", ") })}</p>` : ""}
      <p class="mre-tambor-regla">${t("Parte.Hueco")}</p></div>`
  });
}

/** Lo que nota un grupo en el pulso, en palabras para el Guardián. */
function percepcion(p) {
  const golpes = p.golpes.map((x) => t("Golpe", { tono: t(`Tono.${x.tono}`), donde: t(`Donde.${x.donde}`) })).join(", ");
  if (!p.movida) return t("Quieta", { golpes });
  return t("Movida", { golpes, hacia: t(`Hacia.${p.hacia}`) }) + (p.gira ? t(`Gira.${p.gira}`) : "") + ".";
}

/** Cada pieza de la verdad la llevan un pregenerado y su espejo: avisa cuando solo queda uno vivo (o ninguno). */
const PIEZAS = [["iria", "tomi"], ["dario", "ventura"], ["celia", "gaspar"], ["bruno", "nadia"], ["ocho"]];
const muerto = (a) => !a || a.system.hits?.value >= a.system.hits?.max;
function piezas() {
  const porSlug = (s) => game.actors.find((a) => a.flags?.[ID]?.slug === s);
  return PIEZAS.flatMap((par) => {
    const vivos = par.map(porSlug).filter((a) => !muerto(a));
    if (vivos.length === par.length) return [];
    return [vivos.length ? t("Pieza", { nombre: esc(vivos[0].name) }) : t("PiezaPerdida", { nombre: esc(porSlug(par[0])?.name ?? par[0]) })];
  });
}

// ---------- el panel ----------
let panel = null;
export function abrirPanel() { (panel ??= new PanelTambor()).render({ force: true }); }

class PanelTambor extends ConMemoria(foundry.applications.api.ApplicationV2) {
  static MEMORIA = "panel-tambor";
  static DEFAULT_OPTIONS = {
    id: "mre-tambor", classes: ["mre-tambor"], window: { title: "MRE.Tambor.Titulo", icon: "fa-solid fa-dharmachakra", resizable: true },
    position: { width: 600, height: 720 },
    actions: {
      reloj: PanelTambor.#reloj, latir: () => latir(), reiniciar: PanelTambor.#reiniciar, asomarse: PanelTambor.#asomarse,
      cruzar: PanelTambor.#cruzar, estadoSala: PanelTambor.#estadoSala, ver: (_ev, el) => abrirVisor(el.closest("[data-sala]").dataset.sala), coger: PanelTambor.#coger, comio: PanelTambor.#comio, quitar: PanelTambor.#quitar, anadir: PanelTambor.#anadir
    }
  };
  async _renderHTML() {
    const e = estado(), tb = new Tambor(e.pulso), g = grupos(e);
    const proximo = giranEn(e.pulso + 1).map((z) => t(`Tono.${PLANTAS[z].tono}`)).join(" + ");
    const ahora = giranEn(e.pulso + 1).map(planta).join(", ");
    const libres = game.actors.filter((a) => !(a.id in e.pos)).sort((a, b) => (b.hasPlayerOwner - a.hasPlayerOwner) || a.name.localeCompare(b.name));
    return `
      <div class="mre-tambor-reloj ${reloj.avisado ? "avisado" : ""}">
        <span class="pulso">${t("Pulso", { n: e.pulso })}</span>
        <span class="cuenta" data-cuenta>${this.cuenta()}</span>
        <span class="proximo">${t("Proximo", { golpes: proximo })}</span>
        <button type="button" data-action="reloj"><i class="fa-solid ${e.enMarcha ? "fa-pause" : "fa-play"}"></i> ${t(e.enMarcha ? "Parar" : "Arrancar")}</button>
        <button type="button" data-action="latir" data-tooltip="${t("LatirTip")}"><i class="fa-solid fa-forward-step"></i> ${t("Latir")}</button>
        <button type="button" data-action="reiniciar" data-tooltip="${t("ReiniciarTip")}"><i class="fa-solid fa-rotate-left"></i></button>
      </div>
      ${reloj.avisado ? `<p class="mre-tambor-aviso">${t("Aviso")}</p>` : ""}
      ${piezas().map((p) => `<p class="mre-tambor-aviso"><i class="fa-solid fa-puzzle-piece"></i> ${p}</p>`).join("")}
      <p class="mre-tambor-pista"><i class="fa-solid fa-temperature-high"></i> ${t("Caliente", { lista: ahora })}</p>
      ${Object.entries(g).map(([sala, gente]) => this.grupo(e, tb, sala, gente)).join("") || `<p class="mre-tambor-nadie">${t("Nadie")}</p>`}
      <div class="mre-tambor-anadir">
        <select name="anadir">${libres.map((a) => `<option value="${a.id}">${esc(a.name)}</option>`).join("")}</select>
        <button type="button" data-action="anadir"><i class="fa-solid fa-user-plus"></i> ${t("Anadir")}</button>
      </div>
      <details data-memoria="mapa" ${this.abierto("mapa", false) ? "open" : ""}><summary>${t("Mapa")}</summary>${this.mapa(e, tb, g)}</details>`;
  }

  _replaceHTML(html, content) {
    const arriba = content.scrollTop;
    content.innerHTML = html;
    content.scrollTop = arriba;
  }

  _onRender(context, options) {
    super._onRender(context, options);
    for (const s of this.element.querySelectorAll("select[data-colocar]")) s.addEventListener("change", () => this.colocar(s.dataset.colocar, s.value));
  }

  cuenta() {
    const resto = Math.max(0, periodo() - reloj.acumulado), s = Math.ceil(resto / 1000);
    return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}` + (game.paused && estado().enMarcha ? ` · ${t("EnPausa")}` : "");
  }
  marcarReloj() { const el = this.element.querySelector("[data-cuenta]"); if (el) el.textContent = this.cuenta(); }

  grupo(e, tb, sala, gente) {
    const [[, , z]] = tb.donde(sala), caja = viveresAqui(e, tb, sala), vista = e.asomo[sala], est = estadoDe(e, sala);
    const opciones = Object.keys(SALAS).map((s) => `<option value="${s}" ${s === sala ? "selected" : ""}>${esc(nombreSala(s))}</option>`).join("");
    return `<section class="mre-tambor-grupo" data-sala="${sala}">
      <header><h3>${esc(nombreSala(sala))}</h3><span class="planta">${planta(z)}</span>
        <span class="estados">${Object.entries(ESTADOS).filter(([k]) => k !== "trampa" || tipoDe(sala).startsWith("trampa")).map(([k, ic]) =>
          `<button type="button" data-action="estadoSala" data-estado="${k}" class="${est === k ? "activo" : ""}" data-tooltip="${t(`Estado.${k}`)}"><i class="fa-solid ${ic}"></i></button>`).join("")}
          <button type="button" data-action="ver" data-tooltip="${t("VerTip")}"><i class="fa-solid fa-eye"></i></button></span>
        ${caja ? `<button type="button" data-action="coger" data-clave="${caja[0]}:${tb.giros[caja[0]]}"><i class="fa-solid fa-box-open"></i> ${t("Caja", { n: Math.max(0, gente.length - 1) })}</button>` : ""}</header>
      <ul class="gente">${gente.map((a) => `<li>
        <label><input type="checkbox" name="sel" value="${a}"> ${esc(nombre(a))}</label>
        <span class="hambre ${e.pulso - (e.comio[a] ?? 0) >= HAMBRE ? "mal" : ""}" data-tooltip="${t("HambreTip")}">${t("SinComer", { n: e.pulso - (e.comio[a] ?? 0) })}</span>
        <button type="button" data-action="comio" data-actor="${a}" data-tooltip="${t("ComioTip")}"><i class="fa-solid fa-utensils"></i></button>
        <select data-colocar="${a}" data-tooltip="${t("ColocarTip")}">${opciones}</select>
        <button type="button" data-action="quitar" data-actor="${a}" data-tooltip="${t("QuitarTip")}"><i class="fa-solid fa-xmark"></i></button></li>`).join("")}</ul>
      <div class="puertas">${PUERTAS.map((p) => {
        const [dest] = tb.cruzar(sala, p), letra = LETRA[`${sala}>${dest}`];
        return `<div class="puerta ${vista?.puerta === p ? "vista" : ""}"><span>${t(`Puerta.${p}`)}${letra ? ` <b class="letra">${letra}</b>` : ""}</span>
          <button type="button" data-action="asomarse" data-puerta="${p}" data-tooltip="${t("AsomarseTip")}"><i class="fa-solid fa-eye"></i></button>
          <button type="button" data-action="cruzar" data-puerta="${p}" data-tooltip="${t("CruzarTip")}"><i class="fa-solid fa-door-open"></i></button></div>`;
      }).join("")}</div>
      ${vista ? `<p class="vista">${this.describir(e, tb, vista)}</p>` : ""}
    </section>`;
  }

  /** Lo que hay al otro lado de una escotilla, para el Guardián (lo cuenta él). */
  describir(e, tb, { puerta, dest, entrada }) {
    const cab = `<strong>${t(`Puerta.${puerta}`)}:</strong> `;
    if (!entrada) return cab + t(`Destino.${dest}`);
    const estuvieron = Object.entries(e.visto).filter(([, v]) => v.includes(dest)).map(([a]) => esc(nombre(a)));
    const alli = grupos(e)[dest]?.map((a) => esc(nombre(a)));
    return cab + [
      t("DaA", { sala: esc(nombreSala(dest)), entrada: t(`Puerta.${entrada}`).toLowerCase() }),
      PINTADO[dest] ? t("Pintado", { nombre: PINTADO[dest] }) : "",
      estuvieron.length ? t("Estuvieron", { lista: estuvieron.join(", ") }) : t("Nueva"),
      alli?.length ? t("Alli", { lista: alli.join(", ") }) : "",
      viveresAqui(e, tb, dest) ? t("HayCaja") : ""
    ].filter(Boolean).join(" ");
  }

  mapa(e, tb, g) {
    const viv = tb.viveres();
    return `<div class="mre-tambor-mapa">${[2, 1, 0].map((z) => `<div><h4>${planta(z)}</h4><div class="celdas">${[2, 1, 0].flatMap((y) => [0, 1, 2].map((x) => {
      const sid = tb.en(x, y, z), [, o] = tb.donde(sid), gente = g[sid] ?? [];
      const caja = Object.entries(viv).some(([zz, s]) => s === sid && !e.cogidos.includes(`${zz}:${tb.giros[zz]}`));
      return `<div class="celda ${SALAS[sid].i === null ? "quieta" : ""} ${gente.length ? "ocupada" : ""}" data-tooltip="${esc(nombreSala(sid))}">
        <span class="id">${sid}</span><span class="flecha">${FLECHA[o]}</span>${caja ? `<i class="fa-solid fa-box"></i>` : ""}
        <span class="quien">${gente.map((a) => esc(nombre(a).slice(0, 2))).join(" ")}</span></div>`;
    })).join("")}</div></div>`).join("")}</div><p class="mre-tambor-leyenda">${t("Leyenda")}</p>`;
  }

  async colocar(actor, sala) {
    const e = estado();
    e.pos[actor] = sala; delete e.entrada[actor]; e.visto[actor] = [...new Set([...(e.visto[actor] ?? []), sala])];
    await guardar(e);
  }

  static async #reloj() {
    const e = estado(); e.enMarcha = !e.enMarcha; reloj.ultimo = Date.now();
    await guardar(e);
  }

  static async #reiniciar() {
    const ok = await foundry.applications.api.DialogV2.confirm({ window: { title: t("Titulo") }, content: `<p>${t("ReiniciarAviso")}</p>`, rejectClose: false });
    if (!ok) return;
    const e = estado();
    reloj.acumulado = 0; reloj.avisado = false; localStorage.setItem(claveReloj(), "0");
    await guardar({ ...VACIO, estados: e.estados, pos: Object.fromEntries(Object.keys(e.pos).map((a) => [a, DESPERTAR])), visto: Object.fromEntries(Object.keys(e.pos).map((a) => [a, [DESPERTAR]])) });
  }

  /** Se asoman: el Guardián lee qué hay y el grupo lo ve en su visor, hasta el siguiente pulso. */
  static async #asomarse(_ev, el) {
    const sala = el.closest("[data-sala]").dataset.sala, puerta = el.dataset.puerta, e = estado();
    const [dest, entrada] = new Tambor(e.pulso).cruzar(sala, puerta);
    e.asomo[sala] = e.asomo[sala]?.puerta === puerta ? undefined : { puerta, dest, entrada };   // otro clic la cierra
    if (!e.asomo[sala]) delete e.asomo[sala];
    await guardar(e);
  }
  static async #estadoSala(_ev, el) {
    const sala = el.closest("[data-sala]").dataset.sala, e = estado();
    e.estados[sala] = el.dataset.estado;
    await guardar(e);
  }

  /** Cruzan los marcados del grupo; si no hay ninguno marcado, todo el grupo. */
  static async #cruzar(_ev, el) {
    const caja = el.closest("[data-sala]"), sala = caja.dataset.sala, puerta = el.dataset.puerta, e = estado();
    const [dest, entrada] = new Tambor(e.pulso).cruzar(sala, puerta);
    if (!entrada) return ui.notifications.info(`${t(`Puerta.${puerta}`)}: ${t(`Destino.${dest}`)}`);
    const marcados = [...caja.querySelectorAll("input[name=sel]:checked")].map((i) => i.value);
    const van = marcados.length ? marcados : grupos(e)[sala];
    for (const a of van) { e.pos[a] = dest; e.entrada[a] = entrada; e.visto[a] = [...new Set([...(e.visto[a] ?? []), dest])]; }
    if (!grupos(e)[sala]) delete e.asomo[sala];
    await guardar(e);
    ui.notifications.info(t("Cruzan", { quien: van.map(nombre).join(", "), sala: nombreSala(dest), entrada: t(`Puerta.${entrada}`).toLowerCase() }));
  }

  static async #coger(_ev, el) { const e = estado(); e.cogidos.push(el.dataset.clave); await guardar(e); }
  static async #comio(_ev, el) { const e = estado(); e.comio[el.dataset.actor] = e.pulso; await guardar(e); }
  static async #quitar(_ev, el) {
    const e = estado(), a = el.dataset.actor;
    delete e.pos[a]; delete e.visto[a]; delete e.comio[a]; delete e.entrada[a];
    await guardar(e);
  }
  static async #anadir() {
    const a = this.element.querySelector("select[name=anadir]")?.value;
    if (!a) return;
    const e = estado(); e.pos[a] = DESPERTAR; e.visto[a] = [DESPERTAR]; e.comio[a] = e.pulso;
    await guardar(e);
  }
}

// ---------- registro ----------
export function registrarTambor() {
  game.settings.register(ID, "tambor", { scope: "world", config: false, type: Object, default: VACIO, onChange: () => { panel?.rendered && panel.render(); refrescarVisor(); } });
  game.settings.register(ID, "minutosPulso", {
    name: "MRE.Tambor.Ajuste.Name", hint: "MRE.Tambor.Ajuste.Hint", scope: "world", config: true, type: Number,
    range: { min: 2, max: 5, step: 0.5 }, default: 3
  });
  Hooks.on("updateActor", () => panel?.rendered && panel.render());   // el aviso de piezas sigue a las Heridas
  Hooks.on("getSceneControlButtons", (controls) => {
    if (!game.user.isGM) return;
    const fichas = controls.tokens ?? controls.token;
    if (!fichas) return;
    fichas.tools.mreTambor = { name: "mreTambor", title: "MRE.Tambor.Titulo", icon: "fa-solid fa-dharmachakra", button: true, order: 99, onChange: () => abrirPanel() };
  });
  Hooks.once("ready", () => {
    if (!game.user.isGM) return;
    reloj.acumulado = Number(localStorage.getItem(claveReloj())) || 0;
    reloj.avisado = reloj.acumulado >= periodo() - AVISO_MS;
    setInterval(tic, 1000);
    const e = estado();   // primera vez: siguen a los personajes de los jugadores, despiertos en la sala de los asientos
    if (!Object.keys(e.pos).length && !e.pulso) {
      for (const a of game.actors.filter((x) => x.hasPlayerOwner)) { e.pos[a.id] = DESPERTAR; e.visto[a.id] = [DESPERTAR]; e.comio[a.id] = 0; }
      if (Object.keys(e.pos).length) guardar(e);
    }
  });
}
