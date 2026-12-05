#!/usr/bin/env python3
"""Arte propio de MR- Esclusas de nadie (patrón de mr-reputacion-castineira/tools/arte.py).
Escenas vacías 16:9, figuras de cuerpo entero con alfa (retrato y ficha redonda) y fondos de ayudas sin texto.
Genera con Codex CLI (image_gen), reanudable: salta lo que ya está en art_src/raw.
Uso: python3 tools/arte.py gen [--only a,b] [--jobs 2]   |   python3 tools/arte.py post [--only a,b]"""
import argparse, hashlib, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw

R = Path(__file__).resolve().parent.parent
RAW = R / "art_src" / "raw"
sys.path.insert(0, "/Volumes/Datos_Dock/FoundryVTT/Trabajo LOGO/marca")

ESTILO = ("Art direction for the whole series: gritty used-future industrial science fiction illustration, painterly and textured, late-1970s/1980s film look. "
          "A debtors' prison built inside an orbital ice-and-salt refinery: cramped cube-shaped steel modules with a heavy round hatch on each of their six faces, "
          "mounted on rotating docking couplers; scuffed paint, stencilled serial numbers, condensation, cable bundles, fluorescent tubes and one small red camera light in every room. "
          "Muted palette of cold steel grey, sodium orange and warning red, with harsh practical light. Corporate, bureaucratic and quietly oppressive, not monstrous. "
          "One coherent style across the series. Do not draw any readable text, letters, numbers, logos or watermarks.")

ESCENAS_HECHAS = []
ESCENAS = {
    "00-portada": "Key art: a long corridor of identical cube cells seen from inside one open round hatch, each cell slightly rotated on its coupler, rows of small red camera lights receding into the distance, a single prison uniform sleeve with a sewn number patch in the foreground hanging from a hook, cold and immense.",
    "01-celdas": "A tiny cube prison cell in the evaluation sector: six round hatches, one on each face including floor and ceiling, a fold-down bunk bolted to one wall, a ration slot, an emergency intercom panel with a grille, a ceiling camera with a red light, everything slightly tilted as if the room had just rotated.",
    "02-esclusa": "A cramped airlock cube with two big hatch wheels mounted three metres apart on opposite walls, so two people must turn them at once from inside; red rotating warning beacon, pressure gauges, a thin dirty mattress on the floor with something hidden under it, the far hatch leading to a brighter normal prison block.",
    "03-colada": "An industrial prison laundry inside a steel cube: rows of big front-loading industrial washing machines, drying lines with grey prison uniforms, steam, a small three-seat transfer capsule docked in one round hatch with its door open and a lever beside it.",
    "04-puesto": "A guard post module: a desk with a wall of small monitors showing grainy black and white views of cells, an intercom microphone on a gooseneck, a clipboard and a printed admissions list, a coffee flask, a barred hatch, the screens casting blue light.",
    "05-galera": "A prison galley module: an induction hob, steel counters, stacked sealed ration packs counted out in rows, a paper guard register book open on a lectern, a single folding table, harsh fluorescent light.",
    "06-enfermeria": "A small prison infirmary module: one hospital bed with a thin blanket, a patient monitor on an arm, a wall rack with a single medical oxygen cartridge left, empty clips for the others, disinfectant bottles, clean cold light.",
    "07-aislamiento": "An isolation cell module with padded quilted walls stained with age, papers scattered all over the floor, a broken ceiling camera hanging by its cable with its lens cracked and no light, dim and quiet.",
    "08-control": "The evaluation control module: a curved wall of many screens showing cell feeds and abstract charts of scores, a central terminal desk with a keyboard, a server rack with blinking lights, a cot in the corner, one heavy fixed door with a small window that does not rotate.",
    "09-mesa": "A prison mess hall table seen at the end of a long shift: a long steel table with bolted benches and one extra mismatched chair at its head, empty trays, a single ration pack in the middle, a small porthole in the wall showing the curve of a planet and the dark of space.",
}

FIGURAS = {
    "teo": "Teo, a friendly young man of about 30 in a worn grey prison uniform with a number patch on the sleeve, open approachable face, slightly crooked smile, sleeves rolled up, a faint small scar behind one ear where an implant is.",
    "ines": "Inês Calvo, head of the prison guard, a tired dry woman of about 50 in a dark blue guard uniform with a headset and a tablet, short grey hair, stern but not cruel.",
    "lino": "Lino Mota, a burly dockworker in his 40s in a grey prison uniform with a number patch, a joking grin, big scarred hands, shaved head.",
    "bento": "Bento Sá, a lean quiet dockworker in his 50s in a grey prison uniform with a number patch, grey stubble, serious eyes, arms crossed.",
    "marta": "Marta, a mother in her mid 30s in a grey prison uniform with a number patch, hair tied back, worried calm face, one hand reaching down protectively.",
    "hijos": "Two children aged about 7 and 10 in small grey prison uniforms with number patches, holding hands, the younger one hiding behind the older.",
    "damian": "Damián Ferro, a night prison guard in his 40s in a dark blue guard uniform, neatly groomed, polite pleasant smile, holding his cap politely in front of him; something slightly unsettling about how tidy he is.",
    "sabina": "Sabina, a practical woman of about 30 in a grey prison uniform with a number patch, sleeves rolled, short hair, wary eyes looking sideways towards an exit, a folded paper contract in her hand.",
    "amaro": "Amaro, a frail old man in his late 70s in a grey prison uniform with a number patch, thin, a nasal oxygen tube, laughing while coughing.",
    "nuno": "Nuno Abrantes, a wiry nervous man in his 40s in a grey prison uniform with a number patch, ink-stained fingers, clutching a bundle of papers against his chest, quick suspicious eyes.",
    "guardia": "A prisoner transfer guard in a dark blue armoured guard uniform with a helmet and visor, a stun baton and a holstered sidearm, anonymous and professional.",
}

AYUDAS = {
    "formulario": "A single sheet of cheap off-white corporate form paper with a thin orange header band at the top, a thin rule at the bottom and otherwise a large plain empty area, slight creases and a staple mark in a corner, lying flat seen from above, filling the frame. No boxes, no grid, no lines. Absolutely no text, letters or numbers.",
    "contrato": "A single blank page of thin, slightly yellowed contract paper with a faint coffee ring near the lower corner, soft creases and a punched hole margin on the left, lying flat seen from above, filling the frame. The page is plain and empty. Absolutely no text, letters, numbers or printed lines.",
    "nota": "The blank back of a sheet of cheap printer paper, crumpled and smoothed out again, smudged with graphite fingerprints, lying flat seen from above, filling the frame. Absolutely no text or letters.",
    "pantalla": "A cold green-and-amber CRT style computer terminal screen, seen straight on, filling the frame, with an empty dark panel, faint scanlines, thin frame lines dividing it into a few empty boxes. Absolutely no text, letters, numbers or logos.",
    "tarjeta": "A laminated grey corporate information card with rounded corners, a thin warning-red stripe at the top and hazard chevrons along the bottom edge, slightly scratched, lying flat seen from above, filling the frame. Absolutely no text, letters or numbers.",
}

TAM = {"escena": "1536x1024", "figura": "1024x1536", "ayuda": "1024x1536"}


def lista():
    return ([("escena", k, v) for k, v in ESCENAS.items()] + [("figura", k, v) for k, v in FIGURAS.items()]
            + [("ayuda", k, v) for k, v in AYUDAS.items()])


def valida(p, size):
    try: w, h = Image.open(p).size
    except Exception: return False
    rw, rh = map(int, size.split("x"))
    return min(w, h) >= 900 and abs(w / h - rw / rh) < 0.15


def uno(tipo, clave, desc, modelo):
    out = f"art_src/raw/{tipo}-{clave}.png"; size = TAM[tipo]
    if tipo == "escena" and "portada" not in clave:
        extra = " EMPTY location: absolutely no characters, no people, no bodies, no silhouettes of people."
    elif tipo == "figura":
        extra = " Full body, standing, whole figure visible from head to feet, isolated on a fully transparent background (real alpha channel), no floor, no shadow plane."
    else:
        extra = ""
    prompt = (f"Usa tu herramienta de generación de imágenes para crear UNA sola imagen, tamaño {size}. Descripción: {desc} {ESTILO}{extra}\n"
              f"Después copia EL PNG QUE TU HERRAMIENTA ACABA DE DEVOLVER EN ESTA SESIÓN (usa su ruta exacta; nunca busques el archivo más reciente "
              f"de la carpeta, puede ser de otra sesión) a {out}. No generes más de una imagen ni modifiques otros archivos.")
    t0 = time.time(); r = None
    for _ in range(2):
        r = subprocess.run(["codex", "exec", "-m", modelo, "-c", 'model_reasoning_effort="low"', "--skip-git-repo-check", "-s", "workspace-write", prompt],
                           cwd=R, capture_output=True, text=True, timeout=900, stdin=subprocess.DEVNULL)
        p = R / out
        if p.exists() and not valida(p, size): p.unlink()
        if p.exists(): return f"OK  {tipo}-{clave} {time.time() - t0:.0f}s"
    return f"ERR {tipo}-{clave} {(r.stdout + r.stderr)[-200:]}".replace("\n", " ")


def gen(a):
    RAW.mkdir(parents=True, exist_ok=True)
    only = set(a.only.split(",")) if a.only else None
    todo = [t for t in lista() if (not only or t[1] in only) and not (RAW / f"{t[0]}-{t[1]}.png").exists()]
    print("pendientes:", len(todo), flush=True)
    with ThreadPoolExecutor(a.jobs) as ex:
        for res in ex.map(lambda t: uno(*t, a.modelo), todo): print(res, flush=True)
    h = {}
    for f in sorted(RAW.iterdir()): h.setdefault(hashlib.md5(f.read_bytes()).hexdigest(), []).append(f.name)
    for fs in h.values():
        if len(fs) > 1: print("DUPLICADOS:", fs)
# ---------- posproceso ----------
def guarda(im, rel, q=86):
    p = R / "assets" / rel; p.parent.mkdir(parents=True, exist_ok=True); im.save(p, "WEBP", quality=q, method=6)


def recorta_alfa(im):
    bb = im.getchannel("A").point(lambda v: 255 if v > 12 else 0).getbbox()
    return im.crop(bb) if bb else im


def sin_fondo(im):
    """Si Codex no devolvió alfa real, quita un fondo liso por inundación desde las esquinas."""
    if im.getchannel("A").getextrema()[0] < 250: return im
    rgb = im.convert("RGB"); w, h = rgb.size
    base = Image.new("RGB", (w + 2, h + 2), rgb.getpixel((0, 0))); base.paste(rgb, (1, 1))
    ImageDraw.floodfill(base, (0, 0), (255, 0, 255), thresh=40)
    fondo = Image.eval(ImageChops.difference(base, Image.new("RGB", base.size, (255, 0, 255))).convert("L"), lambda v: 0 if v < 8 else 255)
    im.putalpha(fondo.crop((1, 1, w + 1, h + 1))); return im


def figura(im, lado=1024, visible=0.96, pie=0.02):
    import marca
    alto = round(lado * visible); ancho = round(im.width * alto / im.height)
    if ancho > lado: ancho, alto = lado, round(im.height * lado / im.width)
    im = im.resize((ancho, alto), Image.LANCZOS); out = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
    out.alpha_composite(im, ((lado - ancho) // 2, round(lado * (1 - pie)) - alto)); return marca.hombro(out)


def redondo(cab, lado=400):
    s = min(cab.size); cab = cab.crop(((cab.width - s) // 2, 0, (cab.width + s) // 2, s)).resize((lado, lado), Image.LANCZOS)
    fondo = Image.new("RGBA", (lado, lado), (34, 28, 20, 255)); fondo.alpha_composite(cab)
    m = Image.new("L", (lado, lado), 0); ImageDraw.Draw(m).ellipse((2, 2, lado - 3, lado - 3), fill=255)
    out = Image.new("RGBA", (lado, lado), (0, 0, 0, 0)); out.paste(fondo, (0, 0), m)
    ImageDraw.Draw(out).ellipse((4, 4, lado - 5, lado - 5), outline=(214, 170, 60, 255), width=8); return out


def post(a):
    import marca
    only = set(a.only.split(",")) if a.only else None
    for tipo, clave, _ in lista():
        if only and clave not in only: continue
        raw = RAW / f"{tipo}-{clave}.png"
        if not raw.exists(): continue
        im = Image.open(raw).convert("RGBA")
        if tipo == "ayuda":
            guarda(im.convert("RGB").resize((1024, 1536), Image.LANCZOS), f"ayudas/fondos/{clave}.webp", 88); print("hecho", tipo, clave); continue
        if tipo == "escena":
            w, h = im.size; nh = round(w * 9 / 16); y0 = (h - nh) // 2
            im = im.crop((0, y0, w, y0 + nh)).convert("RGB").resize((2560, 1440), Image.LANCZOS)
            guarda(marca.esquina(im), f"escenas/{clave}.webp", 84)
            guarda(im.resize((400, 225), Image.LANCZOS), f"escenas/thumbs/{clave}.webp", 80)
        else:
            fig = recorta_alfa(sin_fondo(im))
            guarda(figura(fig), f"actores/figuras/{clave}.webp", 88)
            cab = fig.crop((0, 0, fig.width, min(fig.height, int(fig.width * 0.95))))
            ret = Image.new("RGBA", (512, 512), (40, 33, 24, 255)); c = cab.copy(); c.thumbnail((512, 512))
            ret.alpha_composite(c, ((512 - c.width) // 2, 0)); guarda(marca.esquina(ret.convert("RGB")), f"actores/retratos/{clave}.webp")
            guarda(marca.discreta(redondo(cab), 329, 329, 17, contraste=.22), f"actores/tokens/{clave}.webp")
        print("hecho", tipo, clave)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("accion", choices=["gen", "post"]); ap.add_argument("--only")
    ap.add_argument("--jobs", type=int, default=2); ap.add_argument("--modelo", default="gpt-6.1-sol")
    a = ap.parse_args(); gen(a) if a.accion == "gen" else post(a)
