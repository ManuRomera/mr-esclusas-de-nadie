// El Tambor: calco de Trabajo ESCLUSAS/diseno-v2/tambor.py (el modelo de diseño). Sin Foundry: se comprueba en node
// contra la traza de Python con tools/tambor-check.mjs. Todo el estado sale del número de pulso; lo demás es de quien lo use.
//
// 27 cubículos en 3×3×3. La columna (1,1,z) no se mueve. Cada planta es un anillo de 8 que avanza una posición por giro
// y gira un cuarto al salir de una esquina (regla del vagón). Engranajes: abajo gira en cada pulso, cada planta cuando
// la de debajo completa dos giros y en sentido contrario. Víveres: en cada giro de una planta, junto a su sala quieta.

export const DIRS = { 0: [0, 1], 1: [1, 0], 2: [0, -1], 3: [-1, 0] };          // N E S O
export const ANILLO = [[0, 2], [1, 2], [2, 2], [2, 1], [2, 0], [1, 0], [0, 0], [0, 1]];
export const PLANTAS = { 0: { cada: 1, sentido: 1, tono: "grave" }, 1: { cada: 2, sentido: -1, tono: "medio" }, 2: { cada: 4, sentido: 1, tono: "agudo" } };
export const EJE_REJILLA = 0;
export const DESPERTAR = "0E";
export const LOCAL = { frente: 0, derecha: 1, espalda: 2, izquierda: 3 };       // mirando a la rejilla
const NOMBRE = Object.fromEntries(Object.entries(LOCAL).map(([k, v]) => [v, k]));
export const PUERTAS = [...Object.keys(LOCAL), "arriba", "abajo"];
// Orientación inicial de la rejilla de cada sala de anillo (semilla 7 de tambor.py; tools/tambor_ref.py la vuelve a sacar).
const REJILLAS = { "00": 2, "01": 1, "02": 3, "03": 0, "04": 0, "05": 0, "06": 2, "07": 0, "10": 1, "11": 0, "12": 0, "13": 3,
  "14": 3, "15": 0, "16": 1, "17": 0, "20": 3, "21": 0, "22": 0, "23": 1, "24": 0, "25": 3, "26": 0, "27": 1 };

const mod = (a, n) => ((a % n) + n) % n;
export const SALAS = {};
for (const z of [0, 1, 2]) {
  SALAS[`${z}E`] = { z, i: null, o: EJE_REJILLA };
  for (let i = 0; i < 8; i++) SALAS[`${z}${i}`] = { z, i, o: REJILLAS[`${z}${i}`] };
}

/** Giros de cada planta tras `pulso` pulsos. */
export const giros = (pulso) => [0, 1, 2].map((z) => Math.floor(pulso / PLANTAS[z].cada));
/** Plantas que giran en ese pulso. */
export const giranEn = (pulso) => (pulso > 0 ? [0, 1, 2].filter((z) => pulso % PLANTAS[z].cada === 0) : []);

export class Tambor {
  constructor(pulso = 0) { this.pulso = pulso; }
  get giros() { return giros(this.pulso); }

  /** -> [[x, y, z], orientación de la rejilla]. */
  donde(sid) {
    const { z, i, o } = SALAS[sid];
    if (i === null) return [[1, 1, z], o];
    const f = this.giros[z], s = PLANTAS[z].sentido;
    let esquinas = 0;
    for (let k = 0; k < f; k++) if (mod(i + s * k, 2) === 0) esquinas++;
    const [x, y] = ANILLO[mod(i + s * f, 8)];
    return [[x, y, z], mod(o + s * esquinas, 4)];
  }

  en(x, y, z) { return Object.keys(SALAS).find((sid) => { const [c] = this.donde(sid); return c[0] === x && c[1] === y && c[2] === z; }); }

  /** -> [destino, escotilla por la que se entra]. Destino: id, o FOSO / SUMIDERO / CARCASA / SELLADA / CONTROL (entrada null). */
  cruzar(sid, puerta) {
    let [[x, y, z], o] = this.donde(sid);
    if (puerta === "arriba" || puerta === "abajo") {
      z += puerta === "arriba" ? 1 : -1;
      if (x === 1 && y === 1) return [z > 2 ? "CONTROL" : "SELLADA", null];
      if (z < 0 || z > 2) return [z > 2 ? "CARCASA" : "SUMIDERO", null];
      return [this.en(x, y, z), puerta === "arriba" ? "abajo" : "arriba"];
    }
    const d = mod(o + LOCAL[puerta], 4);
    x += DIRS[d][0]; y += DIRS[d][1];
    if (x < 0 || x > 2 || y < 0 || y > 2) return ["FOSO", null];
    const dest = this.en(x, y, z);
    return [dest, NOMBRE[mod(d + 2 - this.donde(dest)[1], 4)]];
  }

  sitioDeViveres(z) {
    const [dx, dy] = DIRS[mod(EJE_REJILLA + PLANTAS[z].sentido * this.giros[z], 4)];
    return this.en(1 + dx, 1 + dy, z);
  }

  /** Planta -> sala con su caja de víveres (solo las plantas que ya han girado). */
  viveres() { return Object.fromEntries([0, 1, 2].filter((z) => this.giros[z] > 0).map((z) => [z, this.sitioDeViveres(z)])); }

  /** Lo que nota quien está en `sid` al pasar del pulso anterior a este: tonos con su altura, y si su sala se mueve. */
  percibir(sid) {
    const giran = giranEn(this.pulso), antes = new Tambor(this.pulso - 1);
    const [[ax, ay, z], oa] = antes.donde(sid), [[dx, dy], od] = this.donde(sid);
    const golpes = giran.map((p) => ({ tono: PLANTAS[p].tono, donde: p < z ? "debajo" : p > z ? "encima" : "alrededor" }));
    if (ax === dx && ay === dy && oa === od) return { golpes, movida: false };
    const dd = Object.keys(DIRS).find((k) => DIRS[k][0] === dx - ax && DIRS[k][1] === dy - ay);
    return { golpes, movida: true, hacia: NOMBRE[mod(dd - oa, 4)], gira: { 0: null, 1: "derecha", 3: "izquierda" }[mod(od - oa, 4)] };
  }
}
