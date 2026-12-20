#!/usr/bin/env python3
"""Variantes de ánimo de las figuras de MR- Esclusas de nadie para MR- Dirección (0.16+): la MISMA figura con otro ánimo.
Incluye el nuevo ánimo «caido» (caído en el suelo o inconsciente).
gen  -> Codex edita art_src/raw/figura-<clave>.png y deja art_src/raw/animo-<clave>-<ánimo>.png
post -> cuadra con la figura base (escala y eje de piernas; «caido» se apoya en la línea del suelo sin desbordar),
        estampa la marca MR en el pie -> assets/actores/animos/<clave>-<ánimo>.webp
hoja -> hoja de control: base y variantes a la escala final, sobre fondo verde.
Uso: python3 tools/animos.py gen|post|hoja [--only clave,clave] [--jobs 3]"""
import argparse, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image

R = Path(__file__).resolve().parent.parent
RAW = R / "art_src" / "raw"
sys.path.insert(0, str(R / "tools"))
sys.path.insert(0, "/Volumes/Datos_Dock/FoundryVTT/Trabajo LOGO/marca")
from arte import FIGURAS, ESTILO, sin_fondo, recorta_alfa, guarda  # noqa: E402

# 5 ánimos por personaje: los 4 clásicos de MR- Dirección en terror + «caido» (caído o inconsciente).
TODOS = {
    "asustado": "terrified: recoiling and hunched, shoulders raised, one hand up protectively near chest or face, eyes wide with dread and breath held",
    "combate": "on guard and braced for danger: feet apart, tense alert stance, holding their own prop/tool/weapon ready (never firing, no smoke or muzzle flash), grim determined look",
    "investigacion": "focused and examining something closely: leaning slightly forward, peering intently at a wall hatch, note or device held in their hands, furrowed brow in concentration",
    "herido": "wounded and exhausted: hunched and limping slightly, one hand pressed against a bleeding side or injured shoulder, scuffed and stained clothes, face grimacing in pain, still standing",
    "caido": "collapsed or unconscious lying flat/curled on the ground: horizontal full-body pose seen slightly from the side/front, head resting limp, eyes closed, arms slack, completely unconscious and motionless on the floor",
}

CLAVES = ("iria", "dario", "celia", "bruno", "marcos", "nadia", "ocho", "tomi", "ventura")

# Matices propios por personaje para que cada variante respete su identidad y equipo
ESPECIFICOS = {
    "iria": {
        "combate": "holding her heavy wrench raised firmly at ready, braced stance, fierce guarded expression",
        "investigacion": "kneeling slightly forward inspecting the airlock key or seam with intense mechanic focus",
    },
    "dario": {
        "combate": "solid defensive bouncer stance, hand gripping his pistol low and ready (not firing), cold watchful eyes",
        "asustado": "shaken and backing half a step, broad shoulders tense, wide haunted eyes staring ahead",
    },
    "celia": {
        "investigacion": "leaning forward peering over her reading glasses holding her medical bag open, sharp clinical focus",
        "combate": "braced defensive stance holding her medical bag tightly as a shield, fierce protective glare",
    },
    "bruno": {
        "combate": "heavy braced union-worker stance, thick envelope tucked tight under one arm, clenched fist raised defensively",
        "investigacion": "studying a folded paper/document from his thick envelope, squinting tiredly in concentration",
    },
    "marcos": {
        "asustado": "rare crack in his calm mask: stepping back stiffly, sweating, eyes darting anxiously, hands slightly raised",
        "combate": "cold calculating defensive stance, tense shoulders, jacket pushed back, watchful calculating gaze",
    },
    "nadia": {
        "investigacion": "squinting shakily at her cracked glowing mobile phone held close in both hands, struggling to focus",
        "asustado": "unsteady and terrified, clutching her cracked mobile phone to her chest, bruised temple visible",
    },
    "ocho": {
        "combate": "still, unnaturally poised defensive stance, multitool gripped steady at side, blank eerie focus",
        "investigacion": "tilting head slightly with clinical precision, examining the open access panel on its neck or a multitool",
        "herido": "damaged android: posture crooked, dark hydraulic/oil smears on coverall, sparkless frayed wires dangling from open neck panel, still standing",
    },
    "tomi": {
        "combate": "balancing fiercely on his splinted broken leg, clutching the pipe crutch raised like a club, scared-but-defiant face",
        "herido": "winces sharply holding his splinted broken leg off the floor, leaning heavily on the pipe crutch",
    },
    "ventura": {
        "combate": "trained prison-guard defensive stance, feet wide, fists raised cautiously, wary ashamed eyes",
        "asustado": "recoiling nervously, wrists showing rope marks, looking over his shoulder in panic",
    },
}

VARIANTES = {k: {**TODOS, **ESPECIFICOS.get(k, {})} for k in CLAVES}
ESCALA = {}


def ruta(clave, animo):
    return f"actores/animos/{clave}-{animo}.webp"


def uno(clave, animos, modelo):
    ref = RAW / f"figura-{clave}.png"
    pendientes = {m: d for m, d in animos.items() if not (RAW / f"animo-{clave}-{m}.png").exists()}
    if not pendientes:
        return f"--  {clave}"
    t0 = time.time()
    r = None
    for _ in range(2):
        lista = "\n".join(f"- art_src/raw/animo-{clave}-{m}.png: {d}." for m, d in pendientes.items())
        prompt = (
            f"La imagen adjunta es la figura de un personaje: {FIGURAS[clave]}\n"
            f"Usa tu herramienta de generación/edición de imágenes, tomando la imagen adjunta como referencia, para crear {len(pendientes)} "
            f"variante(s) de ESTE MISMO PERSONAJE: misma cara, mismo pelo, misma ropa, colores y objetos, mismo estilo pictórico industrial de los "
            f"años 70/80, misma luz. Solo cambia la postura y la expresión. "
            f"Para las variantes de pie: vertical 1024x1536, cuerpo entero de la cabeza a los pies, MISMO TAMAÑO Y ENCUADRE que la referencia. "
            f"Para la variante «caido» (si está en la lista): apaisada 1536x1024 o cuadrada 1024x1024, cuerpo entero tendido/inconsciente en el suelo. "
            f"TODAS con fondo totalmente transparente (canal alfa real), sin suelo ni sombra dibujada, sin texto, sin logotipos. {ESTILO}\n"
            f"Copia cada PNG que tu herramienta devuelva EN ESTA SESIÓN (su ruta exacta, nunca el más reciente de la carpeta) a:\n{lista}\n"
            f"No hagas nada más ni toques otros archivos."
        )
        r = subprocess.run(
            ["codex", "exec", "-m", modelo, "-c", 'model_reasoning_effort="low"', "--skip-git-repo-check",
             "-s", "workspace-write", "-i", str(ref), "--", prompt],
            cwd=R, capture_output=True, text=True, timeout=1800, stdin=subprocess.DEVNULL
        )
        pendientes = {m: d for m, d in pendientes.items() if not (RAW / f"animo-{clave}-{m}.png").exists()}
        if not pendientes:
            return f"OK  {clave} {time.time() - t0:.0f}s"
    return f"ERR {clave} faltan {list(pendientes)} {(r.stdout + r.stderr)[-200:]}".replace("\n", " ")


def eje_piernas(fig):
    baja = fig.getchannel("A").crop((0, int(fig.height * .7), fig.width, fig.height))
    col = [sum(baja.crop((i, 0, i + 1, baja.height)).getdata()) for i in range(baja.width)]
    return sum(i * v for i, v in enumerate(col)) / max(1, sum(col))


def cuadra(clave, animo, im, lado=1024, visible=0.96, pie=0.02, ajuste=1.0):
    """Coloca la variante igual que arte.figura() colocó la base (escala y eje de piernas).
    Para «caido», ajusta por ancho máximo y apoya el cuerpo en la línea del suelo."""
    import marca
    fig = recorta_alfa(sin_fondo(im.convert("RGBA")))
    if animo == "caido":
        alto_max = round(lado * 0.62)
        ancho_max = round(lado * 0.94)
        s = min(ancho_max / fig.width, alto_max / fig.height) * ajuste
        fig = fig.resize((round(fig.width * s), round(fig.height * s)), Image.LANCZOS)
        out = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
        out.alpha_composite(fig, ((lado - fig.width) // 2, round(lado * (1 - pie)) - fig.height))
        return marca.pie(out)
    base = recorta_alfa(sin_fondo(Image.open(RAW / f"figura-{clave}.png").convert("RGBA")))
    s = round(lado * visible) / base.height
    if base.width * s > lado:
        s = lado / base.width
    cx_base = (lado - base.width * s) / 2 + eje_piernas(base) * s
    fig = fig.resize((round(fig.width * s * ajuste), round(fig.height * s * ajuste)), Image.LANCZOS)
    if fig.width > lado or fig.height > lado:
        f = min(lado / fig.width, lado / fig.height)
        fig = fig.resize((round(fig.width * f), round(fig.height * f)), Image.LANCZOS)
    out = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
    x = max(0, min(lado - fig.width, round(cx_base - eje_piernas(fig))))
    y = max(0, round(lado * (1 - pie)) - fig.height)
    out.alpha_composite(fig, (x, y))
    return marca.pie(out)


def post(a):
    for clave, animos in VARIANTES.items():
        if a.only and clave not in a.only:
            continue
        for m in animos:
            p = RAW / f"animo-{clave}-{m}.png"
            if p.exists():
                guarda(cuadra(clave, m, Image.open(p), ajuste=ESCALA.get((clave, m), 1.0)), ruta(clave, m), 88)
                print("hecho", clave, m)


def hoja(a, W=200):
    filas = [k for k in VARIANTES if not a.only or k in a.only]
    out = Image.new("RGB", (W * 6, W * len(filas)), (70, 110, 70))
    for y, k in enumerate(filas):
        for x, src in enumerate([f"actores/figuras/{k}.webp"] + [ruta(k, m) for m in VARIANTES[k]]):
            p = R / "assets" / src
            if p.exists():
                im = Image.open(p).convert("RGBA").resize((W, W))
                out.paste(im, (x * W, y * W), im)
    out.save(a.salida, quality=82)
    print(a.salida)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("accion", choices=["gen", "post", "hoja"])
    ap.add_argument("--only", type=lambda s: s.split(","))
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--modelo", default="gpt-6.1-sol")
    ap.add_argument("--salida", default="/tmp/animos-esclusas.jpg")
    a = ap.parse_args()
    if a.accion == "gen":
        todo = [(k, v) for k, v in VARIANTES.items() if not a.only or k in a.only]
        print("personajes:", len(todo), "variantes:", sum(len(v) for _, v in todo), flush=True)
        with ThreadPoolExecutor(a.jobs) as ex:
            for res in ex.map(lambda kv: uno(kv[0], kv[1], a.modelo), todo):
                print(res, flush=True)
    elif a.accion == "post":
        post(a)
    else:
        hoja(a)
