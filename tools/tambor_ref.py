#!/usr/bin/env python3
"""Traza de referencia del Tambor desde el modelo de diseño (diseno-v2/tambor.py), para que tools/tambor-check.mjs
compruebe que scripts/tambor.mjs hace lo mismo. Uso: python3 tools/tambor_ref.py > tools/tambor-ref.json"""
import json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / "Trabajo ESCLUSAS/diseno-v2"))
from tambor import Tambor, PUERTAS
t = Tambor()
ref = {"rejillas": {sid: o for sid, (z, i, o) in t.salas.items() if i is not None}, "pulsos": []}
for _ in range(40):
    ref["pulsos"].append({"pulso": t.pulso, "donde": {sid: [*t.donde(sid)[0], t.donde(sid)[1]] for sid in sorted(t.salas)},
        "cruzar": {sid: {p: list(t.cruzar(sid, p)) for p in PUERTAS} for sid in sorted(t.salas)},
        "viveres": {str(z): v for z, v in t.viveres.items()}})
    ref["pulsos"][-1]["giran"] = t.latir()
print(json.dumps(ref, ensure_ascii=False))
