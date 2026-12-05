#!/usr/bin/env python3
"""Construye MR- Esclusas de nadie para Mothership (mosh, Foundry v13-v14):
  _data/aventura.json         dos Adventure: es y en (mismos ids: Dirección y enlaces valen para las dos)
  content/direccion-LANG.json paquetes de MR- Dirección
Entradas: content/diarios-LANG.md, assets/ (arte.py, ayudas.py, audio.py), content/primer-plano.json.
Uso: python3 tools/foundry.py   y después   node scripts/build.mjs"""
import hashlib, html, json, re, shutil, sys
from pathlib import Path
from PIL import Image

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "tools")); sys.path.insert(0, "/Volumes/Datos_Dock/FoundryVTT/Trabajo LOGO/marca")
import marca  # noqa: E402
import perspectiva  # noqa: E402

MOD = "mr-esclusas-de-nadie"
VERSION = json.loads((R / "module.json").read_text())["version"]
A = lambda rel: f"modules/{MOD}/assets/{rel}"
CREDITOS = json.load(open(R / "content" / "creditos-audio.json"))
ALF = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
L = lambda es, en: {"es": es, "en": en}
TITULO = L("MR- Esclusas de nadie", "MR- Nobody's Airlocks")


def fid(clave):
    n = int(hashlib.sha256(f"{MOD}:{clave}".encode()).hexdigest(), 16); s = ""
    for _ in range(16): n, r = divmod(n, 62); s += ALF[r]
    return s


# ---------------------------------------------------------------- carpetas
CARPETAS = [("Actor", "presos", L("Los presos", "The prisoners"), "#8a5a1c"), ("Actor", "compania", L("La Compañía", "The Company"), "#7a1f1f"),
            ("Scene", "escenas", TITULO, "#2a3136"), ("JournalEntry", "diarios", TITULO, "#8a5a1c"), ("Playlist", "listas", TITULO, "#8a5a1c")]
FOLD = {k: fid(f"carpeta:{k}") for _, k, _, _ in CARPETAS}


def carpetas(lang):
    return [{"_id": FOLD[k], "name": n[lang], "type": t, "folder": None, "sorting": "m", "sort": (i + 1) * 1000, "color": c,
             "flags": {MOD: {"carpeta": k}}} for i, (t, k, n, c) in enumerate(CARPETAS)]


# ---------------------------------------------------------------- actores (criaturas de mosh 1e; perfiles propios del módulo)
# slug: (carpeta, nombre es, nombre en, genérico, combate (None = no lucha), instinto, armadura, salud, heridas)
CIVIL = (20, 30, 0, 10, 1)
ACTORES = [
    ("teo", "compania", "Teo", "Teo", False, 25, 45, 0, 12, 2),
    ("ines", "compania", "Inês Calvo, jefa de guardia", "Inês Calvo, head of the guard", False, None, 40, 0, 10, 1),
    ("damian", "compania", "Damián Ferro", "Damián Ferro", False, 30, 30, 3, 12, 2),
    ("guardia", "compania", "Guardia de traslado", "Transfer guard", True, 35, 30, 5, 12, 2),
    ("lino", "presos", "Lino Mota", "Lino Mota", False, *CIVIL),
    ("bento", "presos", "Bento Sá", "Bento Sá", False, *CIVIL),
    ("marta", "presos", "Marta", "Marta", False, *CIVIL),
    ("hijos", "presos", "Los hijos de Marta", "Marta's children", False, None, 30, 0, 6, 1),
    ("sabina", "presos", "Sabina", "Sabina", False, *CIVIL),
    ("amaro", "presos", "Amaro", "Amaro", False, *CIVIL),
    ("nuno", "presos", "Nuno Abrantes", "Nuno Abrantes", False, *CIVIL),
]
ACTOR_ID = {a[0]: fid(f"actor:{a[0]}") for a in ACTORES}
BIO = {}  # slug -> {lang: html}, sale de «Quién es quién»


def actor(a, lang):
    slug, carpeta, n_es, n_en, gen, comb, inst, arm, salud, heridas = a
    nombre = n_es if lang == "es" else n_en
    stat = lambda v: {"value": v or 0, "min": 0, "max": 99, "enabled": v is not None}
    return {"_id": ACTOR_ID[slug], "name": nombre, "type": "creature", "img": A(f"actores/retratos/{slug}.webp"),
            "system": {"description": "", "biography": f'<div class="mre-bio">{BIO.get(slug, {}).get(lang, "")}</div>',
                       "health": {"value": salud, "min": 0, "max": salud}, "hits": {"value": 0, "min": 0, "max": heridas},
                       "stats": {"combat": stat(comb), "instinct": stat(inst),
                                 "armor": {"value": arm, "mod": 0, "min": 0, "max": 99, "damageReduction": 0, "cover": "none", "enabled": arm > 0}}},
            "prototypeToken": {"name": nombre.split(",")[0], "displayName": 30, "actorLink": not gen, "disposition": -1 if carpeta == "compania" else 0,
                               "texture": {"src": A(f"actores/figuras/{slug}.webp"), "scaleX": 1, "scaleY": 1, "fit": "contain"},
                               "width": 1, "height": 1, "lockRotation": True, "bar1": {"attribute": "health"}, "displayBars": 20,
                               "sight": {"enabled": False}, "ring": {"enabled": False}},
            "items": [], "effects": [], "folder": FOLD[carpeta], "sort": 0, "ownership": {"default": 0}, "flags": {MOD: {"slug": slug}}}


# ---------------------------------------------------------------- diarios (content/diarios-LANG.md -> HTML)
def enlaces(s, lang):
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?!\w)", r"<em>\1</em>", s)
    s = re.sub(r"@Actor\[([\w-]+)\]\{(.+?)\}", lambda m: f"@UUID[Actor.{ACTOR_ID[m.group(1)]}]{{{m.group(2)}}}", s)
    s = re.sub(r"@Pag\[([\w-]+)\]\{(.+?)\}", lambda m: f"@UUID[{PAG[m.group(1)]}]{{{m.group(2)}}}", s)
    s = re.sub(r"@Ayuda\[(\d)\]\{(.+?)\}", lambda m: f"@UUID[{PAG['ayuda-' + m.group(1)]}]{{{m.group(2)}}}", s)
    return s


def bloques(lineas, lang):
    out, i = [], 0
    while i < len(lineas):
        ln = lineas[i]
        if not ln.strip(): i += 1; continue
        if ln.startswith("> ") or ln == ">":
            ps, cur = [], []
            while i < len(lineas) and (lineas[i].startswith(">")):
                t = lineas[i][1:].strip()
                if t: cur.append(t)
                elif cur: ps.append(" ".join(cur)); cur = []
                i += 1
            if cur: ps.append(" ".join(cur))
            out.append('<div class="narrative">' + "".join(f"<p>{enlaces(p, lang)}</p>" for p in ps) + "</div>")
        elif ln.startswith(":: "):
            caja = []
            while i < len(lineas) and lineas[i].startswith(":: "): caja.append(lineas[i][3:]); i += 1
            tit, cuerpo = caja[0], caja[1:]
            h = "".join(f'<div class="narrative"><p>{enlaces(c[2:], lang)}</p></div>' if c.startswith("> ") else f"<p>{enlaces(c, lang)}</p>" for c in cuerpo)
            out.append(f'<aside class="notable"><h4>{enlaces(tit, lang)}</h4>{h}</aside>')
        elif ln.startswith("### "): out.append(f"<h3>{enlaces(ln[4:], lang)}</h3>"); i += 1
        elif ln.startswith("- "):
            items = []
            while i < len(lineas) and lineas[i].startswith("- "): items.append(lineas[i][2:]); i += 1
            out.append("<ul>" + "".join(f"<li>{enlaces(x, lang)}</li>" for x in items) + "</ul>")
        elif re.match(r"\d+\. ", ln):
            items = []
            while i < len(lineas) and re.match(r"\d+\. ", lineas[i]): items.append(re.sub(r"^\d+\. ", "", lineas[i])); i += 1
            out.append("<ol>" + "".join(f"<li>{enlaces(x, lang)}</li>" for x in items) + "</ol>")
        elif ln.startswith("|"):
            filas = []
            while i < len(lineas) and lineas[i].startswith("|"):
                if not re.match(r"^\|[-| ]+\|$", lineas[i]): filas.append([c.strip() for c in lineas[i].strip("|").split("|")])
                i += 1
            th = "".join(f"<th>{enlaces(c, lang)}</th>" for c in filas[0])
            tb = "".join("<tr>" + "".join(f"<td>{enlaces(c, lang)}</td>" for c in f) + "</tr>" for f in filas[1:])
            out.append(f"<table><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table>")
        else:
            ps = []
            while i < len(lineas) and lineas[i].strip() and not re.match(r"(> |>$|:: |### |- |\||\d+\. )", lineas[i]): ps.append(lineas[i]); i += 1
            out.append(f"<p>{enlaces(' '.join(ps), lang)}</p>")
    return "\n".join(out)


# Fichas de evaluación en blanco, una por tripulante (diario 13): el director las rellena en mesa.
SUJETO = L(("## Sujeto n.º {n} {{sujeto-{n}}}",
            ["| Perfil Tolva | |", "|---|---|", "| Nombre en el expediente | |", "| Motivo de impago | |",
             "| Situación 1 (módulo, elección) | |", "| Situación 2 | |", "| Situación 3 | |", "| Situación 4 | |", "| Situación 5 | La verdad: pendiente |",
             "| Lealtad · Obediencia · Sacrificable | __/10 · __/10 · __/10 |", "| Comentario del evaluador | «» |",
             "| Puja actual · Comprador | ___ créditos · CTR-118 |"]),
           ("## Subject no. {n} {{sujeto-{n}}}",
            ["| Hopper Profile | |", "|---|---|", "| Name on file | |", "| Reason for default | |",
             "| Situation 1 (module, choice) | |", "| Situation 2 | |", "| Situation 3 | |", "| Situation 4 | |", "| Situation 5 | The truth: pending |",
             "| Loyalty · Obedience · Expendable | __/10 · __/10 · __/10 |", "| Evaluator's comment | «» |",
             "| Current bid · Buyer | ___ credits · CTR-118 |"]))


def lee(lang):
    """[(clave diario, nombre, [(clave pagina, nombre, lineas)])]"""
    tit, tabla = SUJETO[lang]; lineas = []
    for ln in (R / "content" / f"diarios-{lang}.md").read_text().splitlines():
        if ln.strip() == "{{SUJETOS}}":
            for n in range(1, 6): lineas += [tit.format(n=n), ""] + tabla + [""]
        else: lineas.append(ln)
    js = []
    for ln in lineas:
        m = re.match(r"^(#{1,2}) (.+?) \{([\w-]+)\}$", ln)
        if m and m.group(1) == "#": js.append((m.group(3), m.group(2), [])); continue
        if m: js[-1][2].append((m.group(3), m.group(2), [])); continue
        if js and js[-1][2]: js[-1][2][-1][2].append(ln)
    return js


PAG = {}
J_AYUDAS = fid("diario:ayudas")
AYUDAS = {1: L("Orden de ingreso", "Admission order"), 2: L("¿Por qué caíste en impago?", "Why did you default?"),
          3: L("El contrato de Sabina, cláusula 31.4", "Sabina's contract, clause 31.4"), 4: L("La nota de Nuno", "Nuno's note"),
          5: L("La pantalla que Damián no mira", "The screen Damián doesn't watch"), 6: L("Perfil Tolva", "Hopper Profile")}


def ids_paginas():
    for jc, _, ps in lee("es"):
        for pc, _, _ in ps: PAG[pc] = f"JournalEntry.{fid('diario:' + jc)}.JournalEntryPage.{fid('pagina:' + jc + ':' + pc)}"
    for n in AYUDAS: PAG[f"ayuda-{n}"] = f"JournalEntry.{J_AYUDAS}.JournalEntryPage.{fid(f'pagina:ayuda:{n}')}"


def creditos(lang):
    es = lang == "es"
    mus = "".join(f"<li><em>{html.escape(m['titulo'])}</em> — {html.escape(m['autor'])} ({m['licencia']})</li>" for m in CREDITOS["musica"])
    bib = "".join(f"<li>{html.escape(m['titulo'])} — {html.escape(m['autor'])} ({m['licencia']})</li>" for m in CREDITOS["biblioteca"])
    if es:
        return (f"<p><em>Esclusas de nadie</em> es una aventura original de Manuel Romera Chinchilla (MR-): texto, escenas, retratos, figuras, ayudas "
                f"y perfiles de los personajes no jugadores. Es una obra independiente para <strong>Mothership 1.ª edición</strong>; no está afiliada a "
                f"Tuesday Knight Games.</p><h3>Música</h3><ul>{mus}</ul><h3>Ambientes y efectos</h3><ul>{bib}</ul>"
                f"<p>Letras: Special Elite (Astigmatic) y Caveat (Impallari Type), licencia SIL Open Font.</p>")
    return (f"<p><em>Nobody's Airlocks</em> is an original adventure by Manuel Romera Chinchilla (MR-): text, scenes, portraits, figures, handouts "
            f"and non-player character profiles. It is an independent work for <strong>Mothership 1st edition</strong>, not affiliated with "
            f"Tuesday Knight Games.</p><h3>Music</h3><ul>{mus}</ul><h3>Ambiences and effects</h3><ul>{bib}</ul>"
            f"<p>Typefaces: Special Elite (Astigmatic) and Caveat (Impallari Type), SIL Open Font Licence.</p>")


def diarios(lang):
    out = []
    for k, (jc, nombre, ps) in enumerate(lee(lang)):
        jid = fid(f"diario:{jc}"); pags = []
        for n, (pc, pn, lineas) in enumerate(ps):
            texto = "\n".join(lineas).replace("{{CREDITOS}}", creditos(lang))
            pags.append({"_id": fid(f"pagina:{jc}:{pc}"), "name": pn, "type": "text", "title": {"show": True, "level": 1}, "sort": (n + 1) * 100,
                         "text": {"format": 1, "content": bloques(texto.splitlines(), lang)}, "ownership": {"default": -1}, "flags": {MOD: {"clave": pc}}})
        if jc == "ayudas":
            jid = J_AYUDAS
            for n, t in AYUDAS.items():
                pags.append({"_id": fid(f"pagina:ayuda:{n}"), "name": f"{n} · {t[lang]}", "type": "image", "title": {"show": False, "level": 1},
                             "sort": n * 100, "src": A(f"ayudas/ayuda-{n}-{lang}.webp"), "image": {"caption": t[lang]},
                             "ownership": {"default": -1}, "flags": {MOD: {"clave": f"ayuda-{n}"}}})
        out.append({"_id": jid, "name": nombre, "pages": pags, "folder": FOLD["diarios"], "sort": k * 100, "ownership": {"default": 0},
                    "flags": {MOD: {"clave": jc}}, "categories": []})
    return out


def bios(lang):
    for jc, _, ps in lee(lang):
        if jc != "personas": continue
        for pc, _, lineas in ps:
            texto = "\n".join(l for l in lineas if not l.startswith("@Actor"))
            BIO.setdefault(pc, {})[lang] = bloques(texto.splitlines(), lang)
    BIO.setdefault("hijos", {}).update(BIO.get("marta", {}))


# ---------------------------------------------------------------- audio
ETIQ = {"ventilacion": L("Ventilación", "Ventilation"), "maquinas": L("Máquinas", "Machinery"), "casco": L("Casco", "Hull"),
        "sirena": L("Sirena del ciclo", "Cycle siren"), "escotilla": L("Escotilla", "Hatch"), "rieles": L("Raíles", "Rails"),
        "volante": L("Volante", "Wheel"), "interfono": L("Intercomunicador", "Intercom"), "pitido": L("Pitido", "Beep"),
        "latido": L("Latido", "Heartbeat"), "papeles": L("Papeles", "Papers"), "disparo": L("Disparo", "Shot"), "golpe": L("Golpe", "Blow")}
ICONO = {"ventilacion": "fan", "maquinas": "gears", "casco": "water", "sirena": "triangle-exclamation", "escotilla": "circle-dot", "rieles": "grip-lines",
         "volante": "circle-notch", "interfono": "tower-broadcast", "pitido": "wave-square", "latido": "heart-pulse", "papeles": "file-lines",
         "disparo": "gun", "golpe": "hand-fist"}
NOMBRE_MUSICA = {"portada": L("La Tolva", "The Hopper"), "celdas": L("El despertar", "The awakening"), "esclusa": L("La esclusa", "The airlock"),
                 "colada": L("La colada", "The laundry"), "puesto": L("El puesto de guardia", "The guard post"), "galera": L("La galera", "The galley"),
                 "enfermeria": L("La enfermería", "The infirmary"), "aislamiento": L("El aislamiento", "Isolation"), "control": L("El control", "Control"),
                 "epilogo": L("La mesa", "The table"), "motivo-tension": L("Tensión", "Tension"), "motivo-combate": L("Forcejeo", "Struggle"),
                 "motivo-melancolia": L("Lo que cuesta", "What it costs")}


def listas(lang):
    tit = {m["clave"]: m["titulo"] for m in CREDITOS["musica"]}
    def snd(clave, nombre, ruta, repetir, vol, i):
        return {"_id": fid(f"sonido:{clave}"), "name": nombre, "path": A(ruta), "playing": False, "repeat": repetir, "volume": vol,
                "fade": 1500, "sort": i * 100, "flags": {MOD: {"slug": clave}}}
    mus = [snd(k, f"{NOMBRE_MUSICA[k][lang]} — {tit[k]}", f"audio/musica/{k}.ogg", True, 0.5, i) for i, k in enumerate(tit) if not k.startswith("motivo-")]
    mot = [snd(k, f"{NOMBRE_MUSICA[k][lang]} — {tit[k]}", f"audio/musica/{k}.ogg", True, 0.5, i) for i, k in enumerate(tit) if k.startswith("motivo-")]
    amb = [snd(f"amb-{p.stem}", ETIQ[p.stem][lang], f"audio/ambientes/{p.name}", True, 0.35, i) for i, p in enumerate(sorted((R / "assets/audio/ambientes").glob("*.ogg")))]
    efe = [snd(f"sfx-{p.stem}", ETIQ[p.stem][lang], f"audio/efectos/{p.name}", False, 0.7, i) for i, p in enumerate(sorted((R / "assets/audio/efectos").glob("*.ogg")))]
    n = L(["Música", "Motivos", "Ambientes", "Efectos"], ["Music", "Motifs", "Ambiences", "Effects"])[lang]
    pl = lambda c, nom, s, i: {"_id": fid(f"lista:{c}"), "name": f"{TITULO[lang][4:]} · {nom}", "mode": -1, "playing": False, "fade": 1500, "sorting": "m",
                               "folder": FOLD["listas"], "sort": i * 100, "sounds": s, "ownership": {"default": 0}, "flags": {MOD: {"slug": c}}}
    return [pl("musica", n[0], mus, 1), pl("motivos", n[1], mot, 2), pl("ambientes", n[2], amb, 3), pl("efectos", n[3], efe, 4)]


# ---------------------------------------------------------------- escenas
# (imagen, nombre es, nombre en, música, efectos y ambientes, figuras, ayudas, página de lectura)
ESC = [
    ("00-portada", "Esclusas de nadie", "Nobody's Airlocks", "portada", ["amb-ventilacion"], [], [], "guia"),
    ("01-celdas", "El despertar", "The awakening", "celdas", ["amb-ventilacion", "sfx-interfono", "sfx-rieles", "sfx-escotilla", "sfx-sirena"], ["teo"], [1, 2], "despertar"),
    ("02-esclusa", "La esclusa de dos llaves", "The two-key airlock", "esclusa", ["amb-ventilacion", "sfx-volante", "sfx-sirena", "sfx-escotilla"], ["lino", "bento", "teo"], [], "esclusa"),
    ("03-colada", "La colada", "The laundry", "colada", ["amb-maquinas", "sfx-escotilla", "sfx-latido"], ["marta", "hijos", "teo"], [], "colada"),
    ("04-puesto", "El puesto de guardia", "The guard post", "puesto", ["amb-ventilacion", "sfx-interfono", "sfx-papeles", "sfx-golpe"], ["damian"], [5], "puesto"),
    ("05-galera", "La galera", "The galley", "galera", ["amb-maquinas", "sfx-papeles", "sfx-escotilla"], ["sabina", "teo"], [3], "galera"),
    ("06-enfermeria", "La enfermería", "The infirmary", "enfermeria", ["amb-ventilacion", "sfx-pitido", "sfx-latido"], ["amaro"], [], "enfermeria"),
    ("07-aislamiento", "El aislamiento", "Isolation", "aislamiento", ["amb-casco", "sfx-papeles"], ["nuno"], [4], "aislamiento"),
    ("08-control", "El módulo de control", "The control module", "control", ["amb-maquinas", "sfx-pitido", "sfx-sirena", "sfx-escotilla", "sfx-disparo"],
     ["teo", "ines", "guardia"], [6], "control"),
    ("09-mesa", "Después", "Afterwards", "epilogo", ["amb-ventilacion"], [], [], "despues"),
]
PRIMER = json.load(open(R / "content" / "primer-plano.json")) if (R / "content" / "primer-plano.json").exists() else {}


def primeros_planos(slug, img, w, h):
    return [{"_id": fid(f"tile:{slug}:primer-plano:{n}"), "texture": {"src": o["src"], "scaleX": 1, "scaleY": 1, "tint": "#ffffff", "alphaThreshold": 0.75,
                                                                     "fit": "fill", "anchorX": 0.5, "anchorY": 0.5},
             "x": round(o["x"] * w), "y": round(o["y"] * h), "width": round(o["w"] * w), "height": round(o["h"] * h),
             "elevation": round(o["base"] * 100, 2), "sort": 0, "rotation": 0, "alpha": 1, "hidden": False, "locked": True,
             "restrictions": {"light": False, "weather": False}, "occlusion": {"mode": 0, "alpha": 0}, "video": {"loop": False, "autoplay": False, "volume": 0},
             "flags": {MOD: {"primerPlano": o["base"]}}} for n, o in enumerate(PRIMER.get(img, []))]


def escenas(lang):
    (R / "assets" / "marca").mkdir(exist_ok=True)
    shutil.copy("/Volumes/Datos_Dock/FoundryVTT/Trabajo LOGO/marca/mr-marca.webm", R / "assets" / "marca" / "mr-marca.webm")
    out = []
    for i, (img, n_es, n_en, *_r) in enumerate(ESC):
        slug = f"e{i:02d}"; nombre = n_es if lang == "es" else n_en
        w, h = Image.open(R / "assets" / "escenas" / f"{img}.webp").size
        mx, my, mw, mh = marca.caja_animada(w, h)
        tile = {"_id": fid(f"tile:{slug}"), "texture": {"src": A("marca/mr-marca.webm"), "scaleX": 1, "scaleY": 1, "tint": "#ffffff", "alphaThreshold": 0,
                                                         "fit": "fill", "anchorX": 0.5, "anchorY": 0.5},
                "x": mx, "y": my, "width": mw, "height": mh, "elevation": 1000, "sort": 0, "rotation": 0, "alpha": 1, "hidden": False, "locked": True,
                "restrictions": {"light": False, "weather": False}, "occlusion": {"mode": 0, "alpha": 0}, "video": {"loop": True, "autoplay": True, "volume": 0}, "flags": {}}
        out.append({"_id": fid(f"escena:{slug}"), "name": f"{i:02d} · {nombre}", "navName": nombre, "active": False, "navigation": i < 9, "navOrder": i,
                    "background": {"src": A(f"escenas/{img}.webp"), "anchorX": 0, "anchorY": 0, "offsetX": 0, "offsetY": 0, "scaleX": 1, "scaleY": 1, "tint": "#ffffff"},
                    "width": w, "height": h, "padding": 0, "backgroundColor": "#0e1214",
                    "grid": {"type": 0, "size": 200, "style": "solidLines", "thickness": 1, "color": "#000000", "alpha": 0, "distance": 1, "units": "m"},
                    "tokenVision": False, "fog": {"exploration": False}, "environment": {"darknessLevel": 0}, "initial": None,
                    "playlist": None, "playlistSound": None, "walls": [], "lights": [], "tokens": [], "notes": [], "tiles": [tile] + primeros_planos(slug, img, w, h),
                    "drawings": [], "sounds": [], "templates": [], "regions": [], "thumb": A(f"escenas/thumbs/{img}.webp"), "folder": FOLD["escenas"],
                    "sort": i * 100, "ownership": {"default": 0}, "flags": {MOD: {"slug": slug, "escena": i}}})
    return out


# ---------------------------------------------------------------- MR- Dirección
def direccion(lang):
    es = lang == "es"
    ref = lambda k: {"flag": [MOD, "slug", k]}
    cue = lambda k: {"label": ETIQ[k.split("-", 1)[1]][lang], "icon": ICONO[k.split("-", 1)[1]], "sound": ref(k)}
    motivos = [("tension", NOMBRE_MUSICA["motivo-tension"], "eye"), ("combate", NOMBRE_MUSICA["motivo-combate"], "hand-fist"),
               ("melancolia", NOMBRE_MUSICA["motivo-melancolia"], "scale-unbalanced")]
    ciclo = L(["Un módulo cambia de sitio.", "Un módulo cambia de sitio.", "Un módulo cambia de sitio.", "Un módulo cambia de sitio.",
               "El ciclo acopla la enfermería o el puesto a su celda: el control queda al lado.",
               "La puja se adjudica: los guardias de traslado entran por la puerta fija del control."],
              ["A module changes place.", "A module changes place.", "A module changes place.", "A module changes place.",
               "The cycle docks the infirmary or the guard post onto their cell: control is next door.",
               "The bid is awarded: the transfer guards come in through control's fixed door."])
    presion = L(["Corte de oxígeno: diez minutos de aire.", "Luces: todo a oscuras salvo el piloto rojo.", "Falsa alarma: despresurización en el módulo de al lado."],
                ["Oxygen cut: ten minutes of air.", "Lights: everything dark except the red light.", "False alarm: depressurisation in the next module."])
    hitos = [("ec7", L("EC-7 es Evaluación Conductual", "BE-7 is Behavioural Evaluation")),
             ("camaras", L("Las cámaras leen el pulso", "The cameras read your pulse")),
             ("clausula", L("La cláusula 31.4", "Clause 31.4")),
             ("perfil", L("Venden lo que hacemos: el Perfil Tolva", "They sell what we do: the Hopper Profile")),
             ("ines", L("Inês no sabe nada", "Inês knows nothing")),
             ("teo", L("Teo es el evaluador", "Teo is the evaluator"))]
    pack = {"schema": 1, "id": MOD, "title": TITULO[lang], "version": VERSION, "author": "Manuel Romera Chinchilla", "license": "MR-",
            "settings": {"fade": 3.5,
                         "motifs": [{"id": i, "label": l[lang], "icon": c, "music": ref(f"motivo-{i}")} for i, l, c in motivos],
                         "effects": [cue("sfx-sirena"), cue("sfx-rieles"), cue("sfx-interfono")],
                         "markers": {"clocks": [
                             {"id": "ciclo", "label": "Ciclo de reacoplamiento" if es else "Re-docking cycle", "segments": 6, "public": True, "announce": True, "phrases": ciclo[lang]},
                             {"id": "presion", "label": "Presión" if es else "Pressure", "segments": 3, "public": False, "announce": False, "phrases": presion[lang]}],
                             "milestones": [{"id": k, "label": l[lang], "public": True} for k, l in hitos]}},
            "scenes": []}
    nombres = {a[0]: (a[2] if es else a[3]) for a in ACTORES}
    for i, (img, n_es, n_en, mus, cues, figs, ays, lectura) in enumerate(ESC):
        pack["scenes"].append({
            "ref": {"flag": [MOD, "slug", f"e{i:02d}"]}, "order": i, "name": n_es if es else n_en,
            "reading": {"uuid": PAG[lectura]}, "music": ref(mus), "motifs": None, "cues": [cue(c) for c in cues], "ambient": None,
            "figures": [{"ref": {"uuid": f"Actor.{ACTOR_ID[f]}"}, "label": nombres[f].split(",")[0]} for f in figs],
            "handouts": [{"ref": {"uuid": PAG[f"ayuda-{n}"]}, "label": f"{n} · {AYUDAS[n][lang]}"} for n in ays],
            "notes": "", "thumb": A(f"escenas/thumbs/{img}.webp"), "stage": perspectiva.stage(img)})
    json.dump(pack, open(R / "content" / f"direccion-{lang}.json", "w"), ensure_ascii=False, indent=1)
    return pack


DESC = L("<p>La tripulación despierta presa en la Tolva, la cárcel de deudores de una refinería orbital. Los módulos cambian de sitio y cada uno trae "
         "una elección que cuesta; averiguar quién los metió ahí, y por qué, es la partida. Una sesión de 3-4 horas para Mothership 1.ª edición: diarios, "
         "diez escenas, retratos y figuras, seis ayudas, fichas de evaluación, banda sonora e integración con MR- Dirección.</p>",
         "<p>The crew wake up as prisoners in the Hopper, the debtors' prison of an orbital refinery. The modules move and each one brings a choice "
         "that costs; finding out who put them there, and why, is the game. A 3-4 hour session for Mothership 1st edition: journals, ten scenes, "
         "portraits and figures, six handouts, evaluation records, a soundtrack and MR- Dirección integration.</p>")


def main():
    ids_paginas()
    advs = []
    for lang in ("es", "en"):
        bios(lang)
        acts = [actor(a, lang) for a in ACTORES]
        for k, d in enumerate(acts): d["sort"] = (k + 1) * 100
        advs.append({"_id": fid(f"aventura:{lang}"), "name": TITULO[lang], "img": A("escenas/00-portada.webp"), "sort": len(advs),
                     "caption": "Mothership 1.ª edición" if lang == "es" else "Mothership 1st edition", "description": DESC[lang],
                     "actors": acts, "items": [], "scenes": escenas(lang), "journal": diarios(lang), "playlists": listas(lang), "tables": [],
                     "macros": [], "cards": [], "combats": [], "folders": carpetas(lang), "flags": {MOD: {"version": VERSION, "lang": lang}}})
        direccion(lang)
    (R / "_data").mkdir(exist_ok=True)
    json.dump(advs, open(R / "_data" / "aventura.json", "w"), ensure_ascii=False)
    json.dump({f"e{i:02d}": PRIMER[e[0]] for i, e in enumerate(ESC) if e[0] in PRIMER}, open(R / "content" / "primer-plano-escenas.json", "w"), indent=1)
    a = advs[0]
    print(f"{len(advs)} aventuras · cada una: {len(a['actors'])} actores, {len(a['scenes'])} escenas, {len(a['journal'])} diarios "
          f"({sum(len(j['pages']) for j in a['journal'])} páginas), {sum(len(p['sounds']) for p in a['playlists'])} sonidos")


if __name__ == "__main__":
    main()
