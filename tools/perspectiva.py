#!/usr/bin/env python3
"""Perspectiva de cada escena para MR- Dirección: horizonte (eye), escala (k) y puntos de suelo libres donde colocar figuras.
Modelo de Dirección: una persona de pie (1,75 m) con los pies en y mide (y − eye) × k del alto de la imagen.
Medido sobre cada fondo con objetos de tamaño conocido (puertas, mesas, barras, armarios). Coordenadas en fracciones de la imagen.
Uso: python3 tools/perspectiva.py [carpeta]  -> simula cada escena pegando figuras reales con esa fórmula (para revisar a ojo)."""
import sys
from pathlib import Path

# imagen: (eye, k, [(x, y_pies), ...])
PERSPECTIVA = {
    "00-portada": (0.50, 1.00, [(0.50, 0.95), (0.35, 0.92), (0.65, 0.92)]),
    "10-memorial": (0.45, 1.25, [(0.55, 0.80), (0.72, 0.88), (0.40, 0.93)]),     # suelo mojado de la derecha, delante del banco
    "11-santa-barbara": (0.45, 1.25, [(0.55, 0.80), (0.75, 0.85), (0.62, 0.95)]),
    "12-control": (0.45, 1.25, [(0.12, 0.96), (0.62, 0.99), (0.88, 0.99)]),       # solo hay suelo delante: consola y mesa ocupan el centro
    "13-foso": (0.45, 1.25, [(0.10, 0.93), (0.60, 0.57), (0.75, 0.57)]),          # la rejilla de delante y la pasarela del fondo
    "14-muelle": (0.45, 1.25, [(0.45, 0.75), (0.60, 0.80), (0.35, 0.88)]),
    "15-despues": (0.33, 0.75, [(0.40, 0.80), (0.55, 0.75), (0.70, 0.72)]),       # horizonte bajo: la llanura helada
    "20-tambor-1": (0.50, 1.15, [(0.42, 0.80), (0.58, 0.80), (0.36, 0.88), (0.64, 0.88)]),  # 3 m de pared al fondo; asientos delante
    "21-tambor-2": (0.50, 1.15, [(0.42, 0.80), (0.58, 0.80), (0.30, 0.90), (0.70, 0.90)]),
}


# imagen: [(cuadrilátero del plano elevado en fracciones, ancho real en m, k del plano)]
PLANOS = {}


def stage(img):
    eye, k, anchors = PERSPECTIVA[img]
    st = {"method": "manual", "mode": "horizon", "eye": eye, "k": k, "fine": 1, "anchors": [list(a) for a in anchors]}
    if img in PLANOS: st["planes"] = [{"quad": q, "widthM": w, "k": pk} for q, w, pk in PLANOS[img]]
    return st


def alto(img, x, y):
    """Altura de una persona con los pies en (x, y), como Dirección (planeK)."""
    eye, k, _ = PERSPECTIVA[img]
    for q, _, pk in PLANOS.get(img, []):
        c = False
        for i in range(4):
            (xi, yi), (xj, yj) = q[i], q[i - 1]
            if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi: c = not c
        if c: k = pk
    return max(0.0, (y - eye) * k)


def simula(out, solo=None):
    from PIL import Image, ImageDraw
    R = Path(__file__).resolve().parent.parent
    figs = ["iria", "marcos", "nadia", "ocho", "bruno"]
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    for img, (eye, k, anchors) in PERSPECTIVA.items():
        if solo and img not in solo: continue
        bg = Image.open(R / "assets" / "escenas" / f"{img}.webp").convert("RGBA"); W, H = bg.size
        d = ImageDraw.Draw(bg); d.line([(0, eye * H), (W, eye * H)], fill=(0, 255, 255, 255), width=3)
        for i, (x, y) in enumerate(sorted(anchors, key=lambda a: a[1])):
            f = Image.open(R / "assets" / "actores" / "figuras" / f"{figs[i % len(figs)]}.webp").convert("RGBA")
            f = f.crop(f.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox())
            h = max(10, round(alto(img, x, y) * H)); w = round(f.width * h / f.height)
            bg.alpha_composite(f.resize((w, h)), (round(x * W - w / 2), round(y * H - h)))
            d.ellipse([x * W - 8, y * H - 8, x * W + 8, y * H + 8], outline=(255, 0, 0, 255), width=3)
        bg.convert("RGB").resize((960, 540)).save(out / f"{img}.png")


if __name__ == "__main__":
    simula(sys.argv[1] if len(sys.argv) > 1 else "/tmp/perspectiva", sys.argv[2].split(",") if len(sys.argv) > 2 else None)
