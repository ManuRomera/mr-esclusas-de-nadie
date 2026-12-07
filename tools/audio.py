#!/usr/bin/env python3
"""Copia la música, ambientes y efectos de la Biblioteca Sonora MR (sin recomprimir) y escribe content/creditos-audio.json
con el autor y la licencia de cada pista (del catálogo). Uso: python3 tools/audio.py"""
import json, shutil
from pathlib import Path
R = Path(__file__).resolve().parent.parent
B = Path("/Volumes/Datos_Dock/Trigkey NAS/Compartido/Biblioteca_Sonora_MR")
E, T = "Musica/espacial-futurista", "Musica/terror-gotico"
MUSICA = {  # clave -> ruta en la biblioteca (Scott Buckley de fondo, MacLeod para el arranque y la calma tensa)
    "portada": f"{T}/misterio/penumbra.ogg", "arranque": f"{E}/misterio/lightless-dawn.ogg", "tension-baja": f"{T}/investigacion/unraveling.ogg",
    "tension-alta": f"{T}/miedo/eyes-in-the-void.ogg", "pico": f"{T}/tension/katabasis-ii.ogg", "calma-tensa": f"{E}/investigacion/long-note-two.ogg",
    "final": f"{T}/miedo/katabasis-i.ogg", "epilogo": f"{T}/anoranza/home-was-you.ogg",
    "motivo-tension": f"{E}/miedo/unseen-horrors.ogg", "motivo-combate": f"{E}/accion/the-complex.ogg", "motivo-melancolia": f"{E}/anoranza/blue-feather.ogg"}
AMBIENTES = {"ventilacion": "Ambientes/estacion-espacial-ventilacion.ogg", "maquinas": "Ambientes/nave-espacial-motor.ogg",
             "casco": "Ambientes/submarino-casco-profundo.ogg"}
EFECTOS = {"sirena": "Efectos/scifi-tecnologia/alarma-sirena.ogg", "escotilla": "Efectos/puertas-pasos/sfx100v2-door-01.ogg",
           "volante": "Efectos/puertas-pasos/sfx100v2-metal-03.ogg", "interfono": "Efectos/scifi-tecnologia/switch-01.ogg",
           "latido": "Efectos/terror-tension/latido-corazon.ogg", "papeles": "Efectos/puertas-pasos/paper-01.ogg",
           "disparo": "Efectos/combate/shot-01.ogg", "golpe": "Efectos/combate/sfx100v2-hit-01.ogg"}
VOCES = Path("/Volumes/Datos_Dock/FoundryVTT/Trabajo ESCLUSAS/audio-voces/final")   # voz sintética (macOS, Mónica): audio-voces/voces.sh
FREESOUND = [  # fuentes de assets/sonido/tambor (tools/sonidos-tambor.sh), todas CC0
    ("Ratchet", "sgossner", "https://freesound.org/s/375709/"), ("single big impact, industrial press", "vestibule-door", "https://freesound.org/s/668993/"),
    ("Metal Impact", "Qvantor", "https://freesound.org/s/879267/"), ("Metal Scrape", "magnuswaker", "https://freesound.org/s/530075/"),
    ("industrial steam pipes hiss hum", "kyles", "https://freesound.org/s/453462/")]

cat = {p["ruta"]: p for p in json.load(open(B / "catalogo.json"))["pistas"]}
cred = {"musica": [], "biblioteca": [], "freesound": []}
shutil.rmtree(R / "assets/audio", ignore_errors=True)
for carpeta, tabla in (("musica", MUSICA), ("ambientes", AMBIENTES), ("efectos", EFECTOS)):
    d = R / "assets/audio" / carpeta; d.mkdir(parents=True, exist_ok=True)
    for k, ruta in tabla.items():
        shutil.copy(B / ruta, d / f"{k}.ogg"); p = cat[ruta]
        (cred["musica"] if carpeta == "musica" else cred["biblioteca"]).append(
            {"clave": k, "titulo": p["nombre"], "autor": p["autor"], "licencia": p["licencia"], "origen": p.get("origen", "")})
d = R / "assets/audio/voces"; d.mkdir(parents=True, exist_ok=True)
for f in VOCES.glob("*.ogg"): shutil.copy(f, d / f.name)
cred["freesound"] = [{"titulo": t, "autor": a, "licencia": "CC0", "origen": o} for t, a, o in FREESOUND]
json.dump(cred, open(R / "content/creditos-audio.json", "w"), ensure_ascii=False, indent=1)
print({k: len(v) for k, v in cred.items()}, sum(f.stat().st_size for f in (R / "assets/audio").rglob("*.ogg")) // 2**20, "MB")
