// El visor: lo que ve cada preso. Una ventana con la sala de su personaje, el barrido rojo del letargo (11 s de pared a pared)
// y la sacudida de cada pulso. Las trampas NO se delatan a primera vista: hasta que el Guardián las revele o las active,
// los jugadores ven el cubículo neutro («vacia»), idéntico a una sala segura.
// El estado es el ajuste del mundo «tambor», que Foundry ya reparte a todos: no hace falta socket.
import { ConMemoria } from "./memoria.mjs";

const ID = "mr-esclusas-de-nadie";
const t = (k, d) => (d ? game.i18n.format(`MRE.Tambor.${k}`, d) : game.i18n.localize(`MRE.Tambor.${k}`));
const esc = (s) => foundry.utils.escapeHTML(String(s));

/** Sala -> qué hay dentro (el decorado de assets/tambor). Las que no salen aquí están vacías. */
export const TIPO = {
  "0E": "asientos", "01": "arnau", "03": "iria", "05": "dario", "07": "trampa-techo", "1E": "expediente", "12": "tecnico",
  "14": "celia", "16": "gaspar", "10": "trampa-agua", "2E": "antesala", "21": "bruno", "22": "ocho", "25": "trampa-gas", "27": "trampa-suelo"
};
export const tipoDe = (sid) => TIPO[sid] ?? "vacia";
export const esTrampa = (sid) => tipoDe(sid).startsWith("trampa");
export const estadoDe = (e, sid) => e.estados?.[sid] ?? "letargo";
export const reveladaDe = (e, sid) => !esTrampa(sid) || Boolean(e.reveladas?.[sid]) || estadoDe(e, sid) === "trampa";

/** Qué imagen ve un jugador (o la escena proyectada): oculta las trampas como sala vacía hasta que se revelen o se disparen. */
export function imagenPublica(sid, est, e) {
  const tipo = esTrampa(sid) && !reveladaDe(e, sid) ? "vacia" : tipoDe(sid);
  return `modules/${ID}/assets/tambor/${tipo}-${est === "luz" ? "luz" : "letargo"}.webp`;
}

const imagen = (sid, est, e, real = false) =>
  real ? `modules/${ID}/assets/tambor/${tipoDe(sid)}-${est === "luz" ? "luz" : "letargo"}.webp` : imagenPublica(sid, est, e);

const api = () => ({ estado: () => ({ pos: {}, entrada: {}, estados: {}, reveladas: {}, asomo: {}, pulso: 0, ...game.settings.get(ID, "tambor") }) });

let visor = null;
/** Abre el visor del jugador o, para el Guardián, el de una sala concreta. */
export function abrirVisor(sala = null, { real = false } = {}) {
  if (visor?.sala !== sala || visor?.real !== real) { visor?.close(); visor = new VisorTambor(sala, real); }
  visor.render({ force: true });
}
export const refrescarVisor = () => visor?.rendered && visor.render();

/** El personaje del jugador que está en el Tambor: el asignado si está dentro; si no, el primero que sea suyo. */
function mio(e) {
  const c = game.user.character?.id;
  return c && e.pos[c] ? c : Object.keys(e.pos).find((a) => game.actors.get(a)?.isOwner);
}

class VisorTambor extends ConMemoria(foundry.applications.api.ApplicationV2) {
  static MEMORIA = "visor-tambor";
  static DEFAULT_OPTIONS = {
    id: "mre-visor", classes: ["mre-visor"], window: { title: "MRE.Tambor.Visor", icon: "fa-solid fa-eye", resizable: true },
    position: { width: 760, height: 470 }
  };
  constructor(sala, real = false) { super(); this.sala = sala; this.real = real && game.user.isGM; this.pulsoVisto = null; }

  async _renderHTML() {
    const e = api().estado();
    const actor = this.sala ? Object.keys(e.pos).find((a) => e.pos[a] === this.sala) : mio(e);
    const sala = this.sala ?? e.pos[actor];
    if (!sala) return `<p class="mre-visor-nada">${t("VisorNada")}</p>`;
    const est = estadoDe(e, sala), asomo = e.asomo?.[sala];
    const sacude = this.pulsoVisto !== null && this.pulsoVisto !== e.pulso;
    const oculta = esTrampa(sala) && !reveladaDe(e, sala);
    this.pulsoVisto = e.pulso;
    return `<figure class="mre-visor-sala est-${est} ${est === "trampa" ? tipoDe(sala) : ""} ${sacude ? "sacude" : ""}">
        <img src="${imagen(sala, est, e, this.real)}" alt="">
        ${this.real && oculta ? `<span class="mre-visor-sello">${t("TrampaOcultaSello")}</span>` : ""}
        ${est === "letargo" ? `<div class="barrido"></div>` : ""}${est === "trampa" ? `<div class="trampa"></div>` : ""}
        ${asomo ? `<figcaption class="asomo"><span>${t(`Puerta.${asomo.puerta}`)}</span>${asomo.entrada
          ? `<img src="${imagen(asomo.dest, estadoDe(e, asomo.dest), e, this.real)}" alt="">` : `<p>${esc(t(`Destino.${asomo.dest}`))}</p>`}</figcaption>` : ""}
      </figure>`;
  }

  _replaceHTML(html, content) { content.innerHTML = html; }
}

export function registrarVisor() {
  Hooks.on("getSceneControlButtons", (controls) => {
    const fichas = controls.tokens ?? controls.token;
    if (!fichas || game.user.isGM) return;
    fichas.tools.mreVisor = { name: "mreVisor", title: "MRE.Tambor.Visor", icon: "fa-solid fa-eye", button: true, order: 99, onChange: () => abrirVisor() };
  });
  Hooks.once("ready", () => { if (!game.user.isGM && mio(api().estado())) abrirVisor(); });
}
