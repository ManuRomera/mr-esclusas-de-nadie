// Efectos visuales y sonoros sincronizados sobre el lienzo principal de Foundry (sin ventanas emergentes).
// Al cambiar de cubículo, encender/apagar la luz o disparar una trampa, todos los clientes ven y oyen el efecto en la escena.
const ID = "mr-esclusas-de-nadie";
const CANAL = `module.${ID}`;
const SFX = `modules/${ID}/assets/audio/efectos`;
const SND = `modules/${ID}/assets/sonido/tambor`;

let capa = null;
let estadoLuz = null;    // null | "luz" | "letargo"
let trampaActiva = null; // null | "trampa-techo" | "trampa-agua" | "trampa-gas" | "trampa-suelo"

function asegurarCapa() {
  if (capa?.isConnected) return capa;
  capa = document.createElement("div");
  capa.id = "mre-canvas-fx";
  capa.innerHTML = `<div class="mre-fx-negro"></div><div class="mre-fx-flash"></div><div class="mre-fx-barrido"></div><div class="mre-fx-trampa"></div>`;
  document.body.appendChild(capa);
  return capa;
}

const reproducir = (src, vol = 0.85, retraso = 0) =>
  setTimeout(() => foundry.audio.AudioHelper.play({ src, volume: vol }, false), retraso);

function sacudirCanvas(fuerte = false) {
  const board = document.getElementById("board") ?? document.body;
  const cls = fuerte ? "mre-canvas-sacude-fuerte" : "mre-canvas-sacude";
  board.classList.remove("mre-canvas-sacude", "mre-canvas-sacude-fuerte");
  void board.offsetWidth;
  board.classList.add(cls);
  setTimeout(() => board.classList.remove(cls), fuerte ? 1800 : 950);
}

function pintarEstado() {
  const el = asegurarCapa();
  el.classList.toggle("fx-letargo", estadoLuz === "letargo");
  el.dataset.trampa = trampaActiva ?? "";
  el.classList.toggle("fx-trampa", Boolean(trampaActiva));
}

function aplicarFx({ tipo, est, trampa, silencioso } = {}) {
  const el = asegurarCapa();
  if (tipo === "cambio") {
    el.classList.remove("fx-transicion");
    void el.offsetWidth;
    el.classList.add("fx-transicion");
    setTimeout(() => el.classList.remove("fx-transicion"), 900);
    estadoLuz = est ?? estadoLuz;
    trampaActiva = est === "trampa" ? (trampa ?? null) : null;
    pintarEstado();
    if (!silencioso) {
      reproducir(`${SFX}/volante.ogg`, 0.7, 0);
      reproducir(`${SFX}/escotilla.ogg`, 0.85, 220);
    }
  } else if (tipo === "luz") {
    estadoLuz = "luz";
    trampaActiva = null;
    pintarEstado();
    el.classList.remove("fx-flash");
    void el.offsetWidth;
    el.classList.add("fx-flash");
    setTimeout(() => el.classList.remove("fx-flash"), 650);
    if (!silencioso) reproducir(`${SFX}/interfono.ogg`, 0.35, 0);
  } else if (tipo === "letargo") {
    estadoLuz = "letargo";
    trampaActiva = null;
    pintarEstado();
    if (!silencioso) reproducir(`${SFX}/golpe.ogg`, 0.45, 0);
  } else if (tipo === "trampa") {
    estadoLuz = "letargo";
    trampaActiva = trampa ?? null;
    pintarEstado();
    sacudirCanvas(true);
    if (!silencioso) {
      if (trampa === "trampa-techo") {
        reproducir(`${SND}/trinquete.ogg`, 0.9, 0);
        reproducir(`${SND}/golpe-grave-alrededor.ogg`, 0.95, 350);
        reproducir(`${SFX}/golpe.ogg`, 0.9, 900);
      } else if (trampa === "trampa-agua") {
        reproducir(`${SND}/siseo.ogg`, 0.9, 0);
        reproducir(`${SFX}/escotilla.ogg`, 0.8, 300);
      } else if (trampa === "trampa-gas") {
        reproducir(`${SND}/siseo.ogg`, 0.95, 0);
        reproducir(`${SFX}/sirena.ogg`, 0.6, 500);
      } else if (trampa === "trampa-suelo") {
        reproducir(`${SFX}/sirena.ogg`, 0.8, 0);
        reproducir(`${SND}/trinquete.ogg`, 0.85, 300);
      } else {
        reproducir(`${SFX}/sirena.ogg`, 0.75, 0);
      }
    }
  } else if (tipo === "sacude") {
    sacudirCanvas(false);
  } else if (tipo === "limpiar") {
    estadoLuz = null;
    trampaActiva = null;
    pintarEstado();
  }
}

/** Aplica el efecto en local y lo difunde al resto de clientes conectados. */
export function emitirFx(payload) {
  aplicarFx(payload);
  try { game.socket.emit(CANAL, payload); } catch (e) { console.warn(`${ID} | socket FX:`, e); }
}

export function registrarFx() {
  Hooks.once("ready", () => {
    asegurarCapa();
    game.socket.on(CANAL, (data) => aplicarFx(data));
  });
  Hooks.on("canvasReady", (canvas) => {
    const slug = canvas.scene?.flags?.[ID]?.slug;
    if (!["e02", "e04"].includes(slug)) {
      estadoLuz = null;
      trampaActiva = null;
      pintarEstado();
    }
  });
}
