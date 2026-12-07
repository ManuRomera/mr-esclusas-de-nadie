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
          "The world of a mining company that owns everything on an ice moon: worn metal, scuffed plastic, grey paint slapped over old stencilled signs, condensation, "
          "cable bundles, fluorescent tubes, sodium-orange work lights and warning red. Muted palette of cold steel grey, rust, sodium orange and alarm red, harsh practical light. "
          "Working-class people with tired, real faces; nobody is glamorous. Corporate, bureaucratic and quietly oppressive. "
          "One coherent style across the series. Do not draw any readable text, letters, numbers, logos or watermarks.")

ESCENAS = {
    "00-portada": "Key art: seen from inside a cramped steel cube cell bathed in red light, one heavy round yellow-framed hatch with a red valve wheel is swinging shut, and through the narrowing gap we glimpse another identical red cube beyond it, and another beyond that, receding; a thin horizontal red scanner line crosses the room; a small brass plaque glints on the back of a bolted lifeboat seat in the foreground. Claustrophobic, cinematic, vertical depth.",
    "10-memorial": "Night at a small, shabby workers' memorial on a mining station concourse: a curved wall of thirty-one small brass name plaques (no readable names), a few cheap plastic flowers and burnt-out candles on the floor, a single sodium lamp, a bench, a vending machine glowing in the background, puddles of condensation, nobody around. Quiet, sad, slightly threatening.",
    "11-santa-barbara": "Memory of a disaster: the interior of a mining platform's lifeboat bay during a pressure-loss emergency, rotating red beacons, frost blowing in, a corridor leading towards a round lifeboat hatch with a yellow frame that is half closed, emergency lights strobing, a fallen helmet and a dropped tool on the grated floor, steam venting. Desaturated, smeared like a bad memory, slightly out of focus at the edges.",
    "12-control": "A cramped control room at the top of an old ore-sorting machine converted into a prison: a curved console of grubby switches and a recording desk with a microphone on a gooseneck, one large video screen glowing pale blue and empty, a red emergency brake lever behind a cage marked with hazard stripes, a grey metal locker, white fluorescent light after the red of the cells, a window of thick glass looking down into dark machinery.",
    "13-foso": "The Pit: a vast dark mechanical shaft around a huge rotating drum of cube cells, gigantic gear rings and pistons, narrow service catwalks with yellow railings crossing the void, chains, hydraulic lines dripping, a cold blue light coming from a distant dock opening at the far end, sparks and steam. Vertiginous and dangerous.",
    "14-muelle": "An underground dock carved into ice: a small corporate shuttle with its boarding ramp down and running lights on, a big round airlock door to the frozen surface beyond, frost on every surface, sodium floodlights, a countdown display panel glowing amber (no readable digits), crates and fuel lines, breath-fog cold.",
    "15-despues": "Afterwards: the frozen surface of an ice moon at dawn, a gas giant low on the horizon, a shuttle's landing marks and fading engine glow in the snow, the small hump of a buried facility's airlock half covered by drifting ice, footprints leading away. Lonely, wide, quiet, a little hope.",
}

FIGURAS = {
    "iria": "Iria Lago, a 41-year-old airlock mechanic woman, wiry and strong, short practical dark hair with grey streaks, oil-stained work overalls with sleeves rolled up over a jacket she wore to go out, a big old airlock key hanging on a cord around her neck like a medal, restless hands holding a wrench, guarded tired eyes.",
    "dario": "Darío Fuentes, a 35-year-old broad-backed night security guard and bouncer, big quiet man, close-cropped hair, a plain dark bomber jacket, standing with his back slightly turned towards a wall as if watching a door, calm low gaze, a holstered pistol.",
    "celia": "Celia Amat, a 52-year-old company doctor, lean and sharp, grey hair pulled back, reading glasses pushed on her head, a long worn coat over hospital scrubs, a cigarette tucked behind one ear, a small medical bag, an appraising look as if counting the people in the room.",
    "bruno": "Bruno Sainz, a 47-year-old ice miner and union delegate, heavy-set with a barrel chest, short beard, a mining company work jacket with patches, a thick paper envelope clutched under his arm, a cough-red face, tired kind eyes, big rough hands.",
    "tomi": "Tomi Vidal, a 19-year-old student tug pilot, skinny, messy hair, a vintage motorcycle jacket, one leg broken and splinted with scrap metal and tape, leaning on a pipe as a crutch, trying to look tougher than he is.",
    "ventura": "Ventura, a prison guard of about 40 caught out: a grey prisoner jumpsuit pulled on over a dark blue guard uniform whose collar shows, short hair, stubble, wary and ashamed eyes, wrists with rope marks.",
    "gaspar": "Gaspar, a gaunt cook of about 60 who has survived too long in a prison, stringy grey hair, a filthy stained cook's apron over layers of rags, a dented pot and a ladle in his hands, hollow cheeks, an unsettling half-smile, lips moving as if counting.",
    "nadia": "Nadia Ibarra, a 38-year-old water-plant chemist, drugged and unsteady, dark hair coming loose, a smart but rumpled coat over a turtleneck, one hand on the wall for balance, a cracked mobile phone in the other, determined eyes struggling to focus, a bruise at her temple.",
    "ocho": "Ocho, a maintenance android of a mining platform: looks almost human, an androgynous bald adult with too-smooth grey-white skin, a faded maintenance coverall with a hazard-stripe collar, a small access panel open on the side of its neck showing wiring, holding a multitool, a polite blank expression, eyes very slightly too still.",
    "marcos": "Marcos Rey, a 50-year-old newly promoted company supervisor, neat silver hair, clean-shaven, a good dark company jacket with a small rank pin, a loose strap of nylon hanging from one wrist, hands in pockets, perfectly calm and reassuring smile when nobody else is calm; a tiny skin-coloured earpiece barely visible in his left ear.",
    "quiros": "Abogada Quirós, a corporate lawyer of about 45 seen as if on a video call: impeccable dark suit, hair in a tight bun, thin elegant glasses, hands folded on a desk, a polite exact expression with nothing behind it; cold pale-blue screen light on her face.",
    "pilar": "Pilar, a woman of about 50 from the previous batch of prisoners, emaciated and very ill, wrapped in a filthy blanket, breathing through a battered oxygen mask, sitting slumped against a cell wall, eyes open and watching.",
    "arnau": "Arnau, a man of about 45 as he was in life: a thin bespectacled warehouse clerk in a cardigan and work shirt, pencil behind his ear, a small notebook in his hand, a nervous meticulous face.",
    "tono": "Toño Ruiz, a company maintenance technician of about 30 as he was in life: a grey company maintenance coverall, a laminated access card on a lanyard around his neck, a tool belt, a cheerful freckled face, a cap pushed back.",
}

AYUDAS = {
    "placa": "A small rectangular engraved brass plaque screwed onto worn grey vinyl seat upholstery, seen straight on and filling the frame, tarnished edges and four screws, its surface left completely blank and smooth. Absolutely no text, letters or numbers.",
    "cuaderno": "An open small squared-paper notebook lying flat seen from above, filling the frame, its pages dirty, dog-eared, stained with water and a smear of dried blood at one corner, a stub of pencil in the gutter, the pages left blank. Absolutely no text, letters, numbers or drawings.",
    "movil": "A cracked, rugged mobile phone lying flat on a steel floor seen from above, its large screen lit and showing an empty dark messaging interface with a few empty speech-bubble shapes, condensation drops on the glass. Absolutely no text, letters or numbers.",
    "panel": "A grimy industrial maintenance control panel set into a steel wall, seen straight on and filling the frame: three large rocker switches in a row with blank metal label plates under each, warning stripes, a cracked indicator lamp, scratched paint. Absolutely no text, letters or numbers.",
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
