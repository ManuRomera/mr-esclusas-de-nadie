// Comprueba que scripts/tambor.mjs hace lo mismo que el modelo de diseño (tools/tambor-ref.json, de tools/tambor_ref.py).
// Uso: node tools/tambor-check.mjs
import { readFileSync } from "node:fs";
import assert from "node:assert/strict";
import { Tambor, PUERTAS, SALAS, giranEn, DESPERTAR } from "../scripts/tambor.mjs";

const ref = JSON.parse(readFileSync(new URL("./tambor-ref.json", import.meta.url)));
for (const p of ref.pulsos) {
  const t = new Tambor(p.pulso);
  for (const sid of Object.keys(SALAS)) {
    const [c, o] = t.donde(sid);
    assert.deepEqual([...c, o], p.donde[sid], `donde ${sid} en el pulso ${p.pulso}`);
    for (const puerta of PUERTAS) assert.deepEqual(t.cruzar(sid, puerta), p.cruzar[sid][puerta], `cruzar ${sid} ${puerta} pulso ${p.pulso}`);
  }
  assert.deepEqual(Object.fromEntries(Object.entries(t.viveres()).map(([k, v]) => [String(k), v])), p.viveres, `víveres pulso ${p.pulso}`);
  assert.deepEqual(giranEn(p.pulso + 1), p.giran, `giran en el pulso ${p.pulso + 1}`);
}
// Percepción: en la sala quieta nunca se mueve; en el anillo de abajo, siempre que gira.
const t = new Tambor(1);
assert.equal(t.percibir(DESPERTAR).movida, false);
assert.equal(t.percibir("03").movida, true);
assert.deepEqual(t.percibir("13").golpes, [{ tono: "grave", donde: "debajo" }]);
console.log(`ok: ${ref.pulsos.length} pulsos idénticos al modelo de diseño (posiciones, escotillas, víveres, compás)`);
