// Panel del Tambor (solo Guardián): reloj de pulsos, grupos separados con color y etiqueta (A, B, C…),
// salas seguras vs. trampas ocultas/reveladas/activas, diagrama 3×3×3 claro y proyección automática
// cubículo a cubículo en la escena principal de Foundry con efectos visuales y sonoros.
import { Tambor, PUERTAS, SALAS, PLANTAS, giranEn, DESPERTAR } from "./tambor.mjs";
import { ConMemoria } from "./memoria.mjs";
import { abrirVisor, refrescarVisor, tipoDe, esTrampa, estadoDe, reveladaDe, imagenPublica } from "./visor-tambor.mjs";
import { emitirFx } from "./escena-fx.mjs";

const ID = "mr-esclusas-de-nadie";
const SND = `modules/${ID}/assets/sonido/tambor`;
const t = (k, d) => (d ? game.i18n.format(`MRE.Tambor.${k}`, d) : game.i18n.localize(`MRE.Tambor.${k}`));
const esc = (s) => foundry.utils.escapeHTML(String(s));
const AVISO_MS = 15000;
const HAMBRE = 10;
const FLECHA = ["↑", "→", "↓", "←"];
const PINTADO = { "03": "LAGO", "05": "FUENTES", "21": "SAINZ" };
const LETRA = { "21>22": "C", "22>21": "C" };
const COLORES_GRUPO = ["#e39a3b", "#4aa3df", "#67c26f", "#c077e5", "#ef6f8e", "#4ecdc4"];
const ETIQ_GRUPO = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";

// ---------- estado (ajuste del mundo) ----------
const VACIO = { pulso: 0, enMarcha: false, autoEscena: true, escenaSala: null, pos: {}, visto: {}, cogidos: [], comio: {}, entrada: {}, estados: {}, reveladas: {}, asomo: {} };
const ESTADOS = [
  { id: "letargo", ic: "fa-wave-square", lbl: "LetargoBtn" },
  { id: "luz", ic: "fa-lightbulb", lbl: "LuzBtn" },
  { id: "trampa", ic: "fa-skull-crossbones", lbl: "TrampaBtn" }
];
export const estado = () => ({ ...foundry.utils.deepClone(VACIO), ...foundry.utils.deepClone(game.settings.get(ID, "tambor") ?? {}) });
const guardar = (e) => game.settings.set(ID, "tambor", e);
const grupos = (e) => Object.entries(e.pos).reduce((g, [a, s]) => ((g[s] ??= []).push(a), g), {});
const metaGrupos = (g) => Object.fromEntries(Object.keys(g).map((sid, i) => [sid, { letra: ETIQ_GRUPO[i % ETIQ_GRUPO.length], color: COLORES_GRUPO[i % COLORES_GRUPO.length] }]));
const nombre = (a) => game.actors.get(a)?.name ?? "?";
const nombreSala = (sid) => (game.i18n.has(`MRE.Tambor.Sala.${sid}`) ? t(`Sala.${sid}`) : t("Sala.vacia", { sid }));
const planta = (z) => t(`Planta.${z}`);
const viveresAqui = (e, tb, sid) => Object.entries(tb.viveres()).find(([z, s]) => s === sid && !e.cogidos.includes(`${z}:${tb.giros[z]}`));
const visitadaPorAlguien = (e, sid) => Object.values(e.visto).some((lista) => lista.includes(sid));

function claseSala(e, sid) {
  if (esTrampa(sid)) {
    if (estadoDe(e, sid) === "trampa") return "trampa-activa";
    return reveladaDe(e, sid) ? "trampa-revelada" : "trampa-oculta";
  }
  return tipoDe(sid) === "vacia" ? "segura" : "especial";
}
const etiquetaClaseSala = (e, sid) => t(`TipoSala.${claseSala(e, sid)}`);

// ---------- sonido: a cada preso, lo suyo ----------
const duenos = (actores) => game.users.filter((u) => !u.isGM && u.active && actores.some((a) => game.actors.get(a)?.testUserPermission(u, "OWNER"))).map((u) => u.id);
function emitir(src, usuarios, retraso = 0) {
  if (!usuarios.length) return;
  setTimeout(() => game.socket.emit("playAudio", { src, volume: 0.9, loop: false, channel: "interface" }, { recipients: usuarios }), retraso);
}
const local = (src, retraso = 0) => setTimeout(() => foundry.audio.AudioHelper.play({ src, volume: 0.8 }, false), retraso);

// ---------- proyección en la escena principal de Foundry ----------
async function proyectarEnEscena(sala, e = estado(), { fx = "cambio", silencioso = false } = {}) {
  const activa = game.scenes.active;
  const esTambor = activa && ["e02", "e04"].includes(activa.flags?.[ID]?.slug);
  const escena = esTambor ? activa : game.scenes.find((s) => s.flags?.[ID]?.slug === "e02") ?? game.scenes.find((s) => s.flags?.[ID]?.slug === "e04");
  if (!escena) return ui.notifications.warn(t("SinEscenaTambor"));
  const est = estadoDe(e, sala);
  const src = imagenPublica(sala, est, e);
  const cambios = { "background.src": src, "environment.darknessLevel": est === "letargo" ? 0.1 : 0 };
  if (escena.background?.src !== src || escena.environment?.darknessLevel !== cambios["environment.darknessLevel"]) {
    await escena.update(cambios);
  }
  if (!esTambor) await escena.activate();
  if (e.escenaSala !== sala) { e.escenaSala = sala; await guardar(e); }
  emitirFx({ tipo: fx, est, trampa: est === "trampa" ? tipoDe(sala) : null, silencioso });
}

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

export async function latir() {
  reloj.acumulado = 0; reloj.avisado = false; localStorage.setItem(claveReloj(), "0");
  const e = estado();
  e.pulso += 1;
  e.asomo = {};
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
  if (e.autoEscena) emitirFx({ tipo: "sacude" });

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

function percepcion(p) {
  const golpes = p.golpes.map((x) => t("Golpe", { tono: t(`Tono.${x.tono}`), donde: t(`Donde.${x.donde}`) })).join(", ");
  if (!p.movida) return t("Quieta", { golpes });
  return t("Movida", { golpes, hacia: t(`Hacia.${p.hacia}`) }) + (p.gira ? t(`Gira.${p.gira}`) : "") + ".";
}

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
    position: { width: 780, height: 820 },
    actions: {
      reloj: PanelTambor.#reloj,
      latir: () => latir(),
      reiniciar: PanelTambor.#reiniciar,
      autoEscena: PanelTambor.#autoEscena,
      limpiarFx: () => emitirFx({ tipo: "limpiar" }),
      asomarse: PanelTambor.#asomarse,
      cruzar: PanelTambor.#cruzar,
      estadoSala: PanelTambor.#estadoSala,
      revelar: PanelTambor.#revelar,
      proyectar: async (_ev, el) => {
        const sala = el.closest("[data-sala]").dataset.sala;
        const e = estado();
        await proyectarEnEscena(sala, e, { fx: "cambio" });
        const vis = esTrampa(sala) && !reveladaDe(e, sala) ? t("Sala.vacia", { sid: sala }) : nombreSala(sala);
        ui.notifications.info(t("Proyectada", { sala: vis, escena: game.scenes.active?.name ?? "" }));
      },
      ver: (_ev, el) => abrirVisor(el.closest("[data-sala]").dataset.sala, { real: false }),
      verReal: (_ev, el) => abrirVisor(el.closest("[data-sala]").dataset.sala, { real: true }),
      verCelda: (_ev, el) => abrirVisor(el.dataset.sala, { real: true }),
      irGrupo: (_ev, el) => this.enfocarGrupo(el.dataset.sala),
      coger: PanelTambor.#coger,
      comio: PanelTambor.#comio,
      quitar: PanelTambor.#quitar,
      anadir: PanelTambor.#anadir
    }
  };

  async _renderHTML() {
    const e = estado(), tb = new Tambor(e.pulso), g = grupos(e), meta = metaGrupos(g);
    const proximo = giranEn(e.pulso + 1).map((z) => t(`Tono.${PLANTAS[z].tono}`)).join(" + ");
    const ahora = giranEn(e.pulso + 1).map(planta).join(", ");
    const libres = game.actors.filter((a) => !(a.id in e.pos)).sort((a, b) => (b.hasPlayerOwner - a.hasPlayerOwner) || a.name.localeCompare(b.name));
    const nGrupos = Object.keys(g).length;
    const pct = Math.min(100, Math.round((reloj.acumulado / Math.max(1, periodo())) * 100));
    const resumenGrupos = Object.entries(g).map(([sid, gente]) => {
      const m = meta[sid], [[, , z]] = tb.donde(sid), clase = claseSala(e, sid), enEscena = e.escenaSala === sid;
      return `<button type="button" class="mre-grupo-pill ${clase} ${enEscena ? "en-escena" : ""}" data-action="irGrupo" data-sala="${sid}" style="--gc:${m.color}" data-tooltip="${esc(t("IrGrupoTip"))}">
        <span class="mre-grupo-insignia" style="background:${m.color}">${m.letra}</span>
        <span class="mre-pill-txt"><strong>${esc(nombreSala(sid))}</strong><small>${planta(z)} · ${gente.length}${enEscena ? " · LIVE" : ""}</small></span>
      </button>`;
    }).join("");
    return `
      <div class="mre-tambor-reloj ${reloj.avisado ? "avisado" : ""}">
        <span class="pulso">${t("Pulso", { n: e.pulso })}</span>
        <span class="cuenta" data-cuenta>${this.cuenta()}</span>
        <span class="proximo">${t("Proximo", { golpes: proximo })}</span>
        <div class="mre-reloj-botones">
          <button type="button" class="mre-btn ${e.autoEscena ? "activo-auto" : ""}" data-action="autoEscena" data-tooltip="${t("AutoEscenaTip")}"><i class="fa-solid fa-clapperboard"></i> ${t("AutoEscena")}</button>
          <button type="button" class="mre-btn" data-action="limpiarFx" data-tooltip="${t("LimpiarFxTip")}"><i class="fa-solid fa-eraser"></i></button>
          <button type="button" class="mre-btn" data-action="reloj"><i class="fa-solid ${e.enMarcha ? "fa-pause" : "fa-play"}"></i> ${t(e.enMarcha ? "Parar" : "Arrancar")}</button>
          <button type="button" class="mre-btn" data-action="latir" data-tooltip="${t("LatirTip")}"><i class="fa-solid fa-forward-step"></i> ${t("Latir")}</button>
          <button type="button" class="mre-btn" data-action="reiniciar" data-tooltip="${t("ReiniciarTip")}"><i class="fa-solid fa-rotate-left"></i></button>
        </div>
        <div class="mre-reloj-barra"><i data-barra style="width:${pct}%"></i></div>
      </div>
      ${reloj.avisado ? `<p class="mre-tambor-aviso">${t("Aviso")}</p>` : ""}
      ${piezas().map((p) => `<p class="mre-tambor-aviso"><i class="fa-solid fa-puzzle-piece"></i> ${p}</p>`).join("")}
      <p class="mre-tambor-pista"><i class="fa-solid fa-temperature-high"></i> ${t("Caliente", { lista: ahora })}</p>
      ${nGrupos ? `<nav class="mre-grupos-resumen">${resumenGrupos}</nav>` : ""}
      <details class="mre-mapa-wrap" data-memoria="mapa" ${this.abierto("mapa", true) ? "open" : ""}>
        <summary><i class="fa-solid fa-cubes"></i> ${t("Mapa")} ${nGrupos > 1 ? `<span class="mre-badge-grupos">${t("GruposActivos", { n: nGrupos })}</span>` : ""}</summary>
        ${this.mapa(e, tb, g, meta)}
      </details>
      ${Object.entries(g).map(([sala, gente]) => this.grupo(e, tb, sala, gente, meta[sala])).join("") || `<p class="mre-tambor-nadie">${t("Nadie")}</p>`}
      <div class="mre-tambor-anadir">
        <select name="anadir">${libres.map((a) => `<option value="${a.id}">${esc(a.name)}</option>`).join("")}</select>
        <button type="button" class="mre-btn" data-action="anadir"><i class="fa-solid fa-user-plus"></i> ${t("Anadir")}</button>
      </div>`;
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
  marcarReloj() {
    const el = this.element.querySelector("[data-cuenta]");
    if (el) el.textContent = this.cuenta();
    const barra = this.element.querySelector("[data-barra]");
    if (barra) barra.style.width = `${Math.min(100, Math.round((reloj.acumulado / Math.max(1, periodo())) * 100))}%`;
  }

  enfocarGrupo(sala) {
    const card = this.element.querySelector(`section.mre-tambor-grupo[data-sala="${sala}"]`);
    if (!card) return;
    card.scrollIntoView({ behavior: "smooth", block: "nearest" });
    card.classList.remove("pulsa");
    void card.offsetWidth;
    card.classList.add("pulsa");
  }

  grupo(e, tb, sala, gente, m) {
    const [[, , z]] = tb.donde(sala), caja = viveresAqui(e, tb, sala), vista = e.asomo[sala], est = estadoDe(e, sala);
    const clase = claseSala(e, sala), rev = reveladaDe(e, sala), trampa = esTrampa(sala), enEscena = e.escenaSala === sala;
    const opciones = Object.keys(SALAS).map((s) => `<option value="${s}" ${s === sala ? "selected" : ""}>${esc(nombreSala(s))}</option>`).join("");
    return `<section class="mre-tambor-grupo ${enEscena ? "en-escena" : ""}" data-sala="${sala}" style="border-top-color:${m.color}">
      <header>
        <span class="mre-grupo-insignia" style="background:${m.color}">${m.letra}</span>
        <h3>${esc(nombreSala(sala))}</h3>
        ${enEscena ? `<span class="mre-live-pill">LIVE</span>` : ""}
        <span class="mre-sala-tipo ${clase}" data-tooltip="${t("TipoSalaTip")}">${etiquetaClaseSala(e, sala)}</span>
        <span class="planta">${planta(z)}</span>
      </header>
      <div class="mre-grupo-toolbar">
        <div class="mre-btn-grupo">
          ${ESTADOS.filter((x) => x.id !== "trampa" || trampa).map((x) =>
            `<button type="button" data-action="estadoSala" data-estado="${x.id}" class="mre-btn ${est === x.id ? `activo-${x.id}` : ""}" data-tooltip="${t(`Estado.${x.id}`)}"><i class="fa-solid ${x.ic}"></i> ${t(x.lbl)}</button>`).join("")}
        </div>
        <div class="mre-btn-grupo">
          ${trampa ? `<button type="button" data-action="revelar" class="mre-btn ${rev ? "activo-rev" : ""}" data-tooltip="${t(rev ? "OcultarTip" : "RevelarTip")}"><i class="fa-solid ${rev ? "fa-eye" : "fa-eye-slash"}"></i> ${t(rev ? "ReveladaBtn" : "OcultaBtn")}</button>` : ""}
          <button type="button" data-action="proyectar" class="mre-btn mre-btn-escena" data-tooltip="${t("ProyectarTip")}"><i class="fa-solid fa-clapperboard"></i> ${t("Proyectar")}</button>
          <button type="button" data-action="ver" class="mre-btn" data-tooltip="${t("VerTip")}"><i class="fa-solid fa-desktop"></i></button>
          ${trampa && !rev ? `<button type="button" data-action="verReal" class="mre-btn" data-tooltip="${t("VerRealTip")}"><i class="fa-solid fa-mask"></i></button>` : ""}
        </div>
        ${caja ? `<button type="button" class="mre-btn mre-btn-caja" data-action="coger" data-clave="${caja[0]}:${tb.giros[caja[0]]}"><i class="fa-solid fa-box-open"></i> ${t("Caja", { n: Math.max(0, gente.length - 1) })}</button>` : ""}
      </div>
      <ul class="gente">${gente.map((a) => `<li>
        <label><input type="checkbox" name="sel" value="${a}"> ${esc(nombre(a))}</label>
        <span class="hambre ${e.pulso - (e.comio[a] ?? 0) >= HAMBRE ? "mal" : ""}" data-tooltip="${t("HambreTip")}">${t("SinComer", { n: e.pulso - (e.comio[a] ?? 0) })}</span>
        <button type="button" class="mre-btn mre-btn-ico" data-action="comio" data-actor="${a}" data-tooltip="${t("ComioTip")}"><i class="fa-solid fa-utensils"></i></button>
        <select data-colocar="${a}" data-tooltip="${t("ColocarTip")}">${opciones}</select>
        <button type="button" class="mre-btn mre-btn-ico" data-action="quitar" data-actor="${a}" data-tooltip="${t("QuitarTip")}"><i class="fa-solid fa-xmark"></i></button></li>`).join("")}</ul>
      <div class="puertas">${PUERTAS.map((p) => {
        const [dest, ent] = tb.cruzar(sala, p), letra = LETRA[`${sala}>${dest}`];
        const avisoTrampa = ent && esTrampa(dest) ? ` <i class="fa-solid fa-triangle-exclamation mre-ico-trampa" data-tooltip="${esc(etiquetaClaseSala(e, dest))}"></i>` : "";
        const ext = !ent ? ` <b class="mre-dest-ext" data-tooltip="${esc(t(`Destino.${dest}`))}">${esc(t(`DestinoCorto.${dest}`))}</b>` : "";
        return `<div class="puerta ${vista?.puerta === p ? "vista" : ""} ${!ent ? "externa" : ""}">
          <span class="puerta-lbl">${t(`Puerta.${p}`)}${letra ? ` <b class="letra">${letra}</b>` : ""}${ext}${avisoTrampa}</span>
          <button type="button" class="mre-btn mre-btn-ico" data-action="asomarse" data-puerta="${p}" data-tooltip="${t("AsomarseTip")}"><i class="fa-solid fa-eye"></i></button>
          <button type="button" class="mre-btn mre-btn-ico" data-action="cruzar" data-puerta="${p}" data-tooltip="${t("CruzarTip")}"><i class="fa-solid fa-door-open"></i></button></div>`;
      }).join("")}</div>
      ${vista ? `<p class="vista">${this.describir(e, tb, vista)}</p>` : ""}
    </section>`;
  }

  describir(e, tb, { puerta, dest, entrada }) {
    const cab = `<strong>${t(`Puerta.${puerta}`)}:</strong> `;
    if (!entrada) return cab + t(`Destino.${dest}`);
    const estuvieron = Object.entries(e.visto).filter(([, v]) => v.includes(dest)).map(([a]) => esc(nombre(a)));
    const alli = grupos(e)[dest]?.map((a) => esc(nombre(a)));
    return cab + [
      t("DaA", { sala: esc(nombreSala(dest)), entrada: t(`Puerta.${entrada}`).toLowerCase() }),
      esTrampa(dest) ? `<strong>[${esc(etiquetaClaseSala(e, dest))}]</strong>` : "",
      PINTADO[dest] ? t("Pintado", { nombre: PINTADO[dest] }) : "",
      estuvieron.length ? t("Estuvieron", { lista: estuvieron.join(", ") }) : t("Nueva"),
      alli?.length ? t("Alli", { lista: alli.join(", ") }) : "",
      viveresAqui(e, tb, dest) ? t("HayCaja") : ""
    ].filter(Boolean).join(" ");
  }

  mapa(e, tb, g, meta) {
    const viv = tb.viveres();
    return `<div class="mre-tambor-mapa">${[2, 1, 0].map((z) => `<div class="mre-planta"><h4>${planta(z)}</h4><div class="celdas">${[2, 1, 0].flatMap((y) => [0, 1, 2].map((x) => {
      const sid = tb.en(x, y, z), [, o] = tb.donde(sid), gente = g[sid] ?? [], m = meta[sid];
      const clase = claseSala(e, sid), vista = visitadaPorAlguien(e, sid);
      const caja = Object.entries(viv).some(([zz, s]) => s === sid && !e.cogidos.includes(`${zz}:${tb.giros[zz]}`));
      const tip = `${nombreSala(sid)} · ${etiquetaClaseSala(e, sid)}${gente.length ? ` · ${gente.map(nombre).join(", ")}` : ""}`;
      return `<button type="button" class="celda ${SALAS[sid].i === null ? "quieta" : ""} ${clase} ${vista ? "visitada" : ""} ${gente.length ? "ocupada" : ""} ${e.escenaSala === sid ? "en-escena" : ""}" data-action="verCelda" data-sala="${sid}" data-tooltip="${esc(tip)}" style="${m ? `--gc:${m.color}` : ""}">
        <span class="c-top"><span class="id">${sid}</span><span class="flecha">${FLECHA[o]}</span></span>
        <span class="c-mid">${gente.length ? `<span class="quien">${gente.map((a) => esc(nombre(a).slice(0, 2))).join(" ")}</span>` : ""}</span>
        <span class="c-bot">
          ${m ? `<span class="mre-celda-grupo" style="background:${m.color}">${m.letra}</span>` : `<span></span>`}
          <span class="c-icos">
            ${esTrampa(sid) ? `<i class="fa-solid ${clase === "trampa-oculta" ? "fa-triangle-exclamation" : "fa-skull-crossbones"} trampa-ico"></i>` : ""}
            ${caja ? `<i class="fa-solid fa-box box-ico"></i>` : ""}
          </span>
        </span>
      </button>`;
    })).join("")}</div></div>`).join("")}</div>
    <p class="mre-tambor-leyenda">${t("LeyendaMapa")}</p>`;
  }

  async colocar(actor, sala) {
    const e = estado();
    e.pos[actor] = sala; delete e.entrada[actor]; e.visto[actor] = [...new Set([...(e.visto[actor] ?? []), sala])];
    await guardar(e);
    if (e.autoEscena) await proyectarEnEscena(sala, e, { fx: "cambio" });
  }

  static async #reloj() {
    const e = estado(); e.enMarcha = !e.enMarcha; reloj.ultimo = Date.now();
    await guardar(e);
  }

  static async #autoEscena() {
    const e = estado(); e.autoEscena = !e.autoEscena;
    await guardar(e);
  }

  static async #reiniciar() {
    const ok = await foundry.applications.api.DialogV2.confirm({ window: { title: t("Titulo") }, content: `<p>${t("ReiniciarAviso")}</p>`, rejectClose: false });
    if (!ok) return;
    const e = estado();
    reloj.acumulado = 0; reloj.avisado = false; localStorage.setItem(claveReloj(), "0");
    emitirFx({ tipo: "limpiar" });
    await guardar({ ...VACIO, autoEscena: e.autoEscena, estados: e.estados, reveladas: {}, pos: Object.fromEntries(Object.keys(e.pos).map((a) => [a, DESPERTAR])), visto: Object.fromEntries(Object.keys(e.pos).map((a) => [a, [DESPERTAR]])) });
  }

  static async #asomarse(_ev, el) {
    const sala = el.closest("[data-sala]").dataset.sala, puerta = el.dataset.puerta, e = estado();
    const [dest, entrada] = new Tambor(e.pulso).cruzar(sala, puerta);
    e.asomo[sala] = e.asomo[sala]?.puerta === puerta ? undefined : { puerta, dest, entrada };
    if (!e.asomo[sala]) delete e.asomo[sala];
    await guardar(e);
  }

  static async #estadoSala(_ev, el) {
    const sala = el.closest("[data-sala]").dataset.sala, e = estado();
    const nuevo = el.dataset.estado;
    e.estados[sala] = nuevo;
    if (nuevo === "trampa") e.reveladas = { ...(e.reveladas ?? {}), [sala]: true };
    await guardar(e);
    if (e.autoEscena || e.escenaSala === sala) {
      await proyectarEnEscena(sala, e, { fx: nuevo });
    }
  }

  static async #revelar(_ev, el) {
    const sala = el.closest("[data-sala]").dataset.sala, e = estado();
    e.reveladas ??= {};
    if (e.reveladas[sala]) delete e.reveladas[sala]; else e.reveladas[sala] = true;
    await guardar(e);
    if (e.autoEscena || e.escenaSala === sala) {
      await proyectarEnEscena(sala, e, { fx: "cambio", silencioso: true });
    }
  }

  static async #cruzar(_ev, el) {
    const caja = el.closest("[data-sala]"), sala = caja.dataset.sala, puerta = el.dataset.puerta, e = estado();
    const [dest, entrada] = new Tambor(e.pulso).cruzar(sala, puerta);
    if (!entrada) return ui.notifications.info(`${t(`Puerta.${puerta}`)}: ${t(`Destino.${dest}`)}`);
    const marcados = [...caja.querySelectorAll("input[name=sel]:checked")].map((i) => i.value);
    const van = marcados.length ? marcados : grupos(e)[sala];
    for (const a of van) { e.pos[a] = dest; e.entrada[a] = entrada; e.visto[a] = [...new Set([...(e.visto[a] ?? []), dest])]; }
    if (!grupos(e)[sala]) delete e.asomo[sala];
    await guardar(e);
    if (e.autoEscena) await proyectarEnEscena(dest, e, { fx: "cambio" });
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
  Hooks.on("updateActor", () => panel?.rendered && panel.render());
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
    const e = estado();
    if (!Object.keys(e.pos).length && !e.pulso) {
      for (const a of game.actors.filter((x) => x.hasPlayerOwner)) { e.pos[a.id] = DESPERTAR; e.visto[a.id] = [DESPERTAR]; e.comio[a.id] = 0; }
      if (Object.keys(e.pos).length) guardar(e);
    }
  });
}
