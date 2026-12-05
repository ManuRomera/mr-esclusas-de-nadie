#!/usr/bin/env python3
"""Copia la música, ambientes y efectos de la Biblioteca Sonora MR (sin recomprimir) y escribe content/creditos-audio.json
con el autor y la licencia de cada pista (del catálogo). Uso: python3 tools/audio.py"""
import json, shutil
from pathlib import Path
R = Path(__file__).resolve().parent.parent
B = Path("/Volumes/Datos_Dock/Trigkey NAS/Compartido/Biblioteca_Sonora_MR")
E, P, C = "Musica/espacial-futurista", "Musica/postapocaliptico", "Musica/cyberpunk-synth"
MUSICA = {  # clave -> ruta en la biblioteca
    "portada": f"{C}/misterio/black-vortex.ogg", "celdas": f"{E}/misterio/lightless-dawn.ogg", "esclusa": f"{E}/tension/nerves.ogg",
    "colada": f"{P}/tension/wounded.ogg", "puesto": f"{E}/investigacion/long-note-two.ogg", "galera": f"{P}/misterio/aftermath.ogg",
    "enfermeria": f"{E}/calma/at-rest.ogg", "aislamiento": f"{E}/miedo/shadowlands-5-antechamber.ogg", "control": f"{E}/tension/long-note-three.ogg",
    "epilogo": f"{P}/anoranza/lost-time.ogg",
    "motivo-tension": f"{E}/tension/anxiety.ogg", "motivo-combate": f"{E}/accion/the-complex.ogg", "motivo-melancolia": f"{P}/calma/heart-of-nowhere.ogg"}
AMBIENTES = {"ventilacion": "Ambientes/estacion-espacial-ventilacion.ogg", "maquinas": "Ambientes/nave-espacial-motor.ogg",
             "casco": "Ambientes/submarino-casco-profundo.ogg"}
EFECTOS = {"sirena": "Efectos/scifi-tecnologia/alarma-sirena.ogg", "escotilla": "Efectos/puertas-pasos/sfx100v2-door-01.ogg",
           "rieles": "Efectos/puertas-pasos/metal-12.ogg", "volante": "Efectos/puertas-pasos/sfx100v2-metal-03.ogg",
           "interfono": "Efectos/scifi-tecnologia/switch-01.ogg", "pitido": "Efectos/scifi-tecnologia/menu-select-00.ogg",
           "latido": "Efectos/terror-tension/latido-corazon.ogg", "papeles": "Efectos/puertas-pasos/paper-01.ogg",
           "disparo": "Efectos/combate/shot-01.ogg", "golpe": "Efectos/combate/sfx100v2-hit-01.ogg"}

cat = {p["ruta"]: p for p in json.load(open(B / "catalogo.json"))["pistas"]}
cred = {"musica": [], "biblioteca": [], "freesound": []}
shutil.rmtree(R / "assets/audio", ignore_errors=True)
for carpeta, tabla in (("musica", MUSICA), ("ambientes", AMBIENTES), ("efectos", EFECTOS)):
    d = R / "assets/audio" / carpeta; d.mkdir(parents=True, exist_ok=True)
    for k, ruta in tabla.items():
        shutil.copy(B / ruta, d / f"{k}.ogg"); p = cat[ruta]
        (cred["musica"] if carpeta == "musica" else cred["biblioteca"]).append(
            {"clave": k, "titulo": p["nombre"], "autor": p["autor"], "licencia": p["licencia"], "origen": p.get("origen", "")})
json.dump(cred, open(R / "content/creditos-audio.json", "w"), ensure_ascii=False, indent=1)
print({k: len(v) for k, v in cred.items()}, sum(f.stat().st_size for f in (R / "assets/audio").rglob("*.ogg")) // 2**20, "MB")
