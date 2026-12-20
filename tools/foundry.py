#!/usr/bin/env python3
"""Construye MR- Esclusas de nadie para Mothership (mosh, Foundry v13-v14):
  _data/aventura.json         dos Adventure: es y en (mismos ids: Dirección y enlaces valen para las dos)
  content/direccion-LANG.json paquetes de MR- Dirección
Entradas: content/diarios-LANG.md, content/hojas-LANG.md, assets/ (arte.py, ayudas.py, audio.py, renders del Tambor),
content/primer-plano.json, ../mr-mothership-es/_data/habilidades.json (nombres y textos de las habilidades en español).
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
CARPETAS = [("Actor", "pjs", L("Los cuatro", "The four"), "#8a5a1c"), ("Actor", "recambios", L("En el Tambor", "In the Drum"), "#5a6b4a"),
            ("Actor", "compania", L("La Compañía", "The Company"), "#7a1f1f"), ("Actor", "antes", L("La tanda anterior", "The previous batch"), "#4a4f55"),
            ("Scene", "escenas", TITULO, "#2a3136"), ("JournalEntry", "diarios", TITULO, "#8a5a1c"), ("Playlist", "listas", TITULO, "#8a5a1c")]
FOLD = {k: fid(f"carpeta:{k}") for _, k, _, _ in CARPETAS}


def carpetas(lang):
    return [{"_id": FOLD[k], "name": n[lang], "type": t, "folder": None, "sorting": "m", "sort": (i + 1) * 1000, "color": c,
             "flags": {MOD: {"carpeta": k}}} for i, (t, k, n, c) in enumerate(CARPETAS)]


# ---------------------------------------------------------------- personajes (mosh "character")
# slug, carpeta, nombre, clase, (Fue, Vel, Int, Com, Cor, Mie, Cue), salud, heridas, habilidades (nombre del icono de mosh)
CLASE = {"tripulante": L("Tripulante", "Teamster"), "marine": L("Marine", "Marine"), "cientifica": L("Científica", "Scientist"), "androide": L("Androide", "Android")}
PJS = [
    ("iria", "pjs", "Iria Lago", "tripulante", (41, 35, 38, 32, 28, 30, 32), 16, 2, ["Industrial Equipment", "Zero-G", "Jurry-Rigging", "Mechanical Repair"]),
    ("dario", "pjs", "Darío Fuentes", "marine", (35, 33, 28, 44, 20, 38, 32), 17, 3, ["Military Training", "Athletics", "Firearms"]),
    ("celia", "pjs", "Celia Amat", "cientifica", (27, 29, 53, 26, 54, 21, 19), 14, 2, ["Chemistry", "Computers", "Field Medicine", "Pathology", "Surgery"]),
    ("bruno", "pjs", "Bruno Sainz", "tripulante", (45, 33, 35, 36, 29, 32, 35), 18, 2, ["Industrial Equipment", "Zero-G", "Geology", "Asteroid Mining"]),
    ("tomi", "recambios", "Tomi Vidal", "tripulante", (30, 38, 36, 30, 30, 28, 30), 14, 2, ["Industrial Equipment", "Zero-G", "Piloting"]),
    ("ventura", "recambios", "Ventura", "marine", (38, 32, 30, 42, 22, 36, 34), 16, 3, ["Military Training", "Athletics", "Firearms"]),
    ("gaspar", "recambios", "Gaspar", "tripulante", (34, 28, 32, 30, 24, 30, 32), 15, 2, ["Industrial Equipment", "Zero-G", "Wilderness Survival"]),
    ("nadia", "recambios", "Nadia Ibarra", "cientifica", (26, 30, 46, 24, 44, 22, 22), 13, 2, ["Chemistry", "Computers", "Pharmacology"]),
    ("ocho", "recambios", "Ocho", "androide", (35, 33, 55, 22, 30, 80, 30), 18, 3, ["Linguistics", "Computers", "Maths", "Robotics"]),
]
SK_EN = {"Jurry-Rigging": "Jury-Rigging", "Maths": "Mathematics"}
STATS = [("strength", "Strength", "Check"), ("speed", "Speed", "Check"), ("intellect", "Intellect", "Check"), ("combat", "Combat", "Check"),
         ("sanity", "Sanity", "Save"), ("fear", "Fear", "Save"), ("body", "Body", "Save")]
HAB = {}
for s in json.load(open(R.parent / "mr-mothership-es" / "_data" / "habilidades.json")):
    HAB.setdefault(s["img"].rsplit("/", 1)[1][:-4].replace("%20", " "), s)  # el primero de cada icono es el del manual básico

# PNJ: criaturas de mosh 1e, perfiles propios del módulo
# slug, carpeta, nombre es, nombre en, combate (None = no lucha), instinto, armadura, salud, heridas
PNJS = [
    ("marcos", "compania", "Marcos Rey", "Marcos Rey", 35, 40, 0, 14, 2),
    ("quiros", "compania", "Quirós, la Voz", "Quirós, the Voice", None, 55, 0, 10, 1),
    ("pilar", "antes", "Pilar", "Pilar", 25, 35, 0, 8, 1),
    ("arnau", "antes", "Arnau", "Arnau", None, None, 0, 1, 1),
    ("tono", "antes", "Toño Ruiz", "Toño Ruiz", None, None, 0, 1, 1),
]
ACTOR_ID = {a[0]: fid(f"actor:{a[0]}") for a in PJS + PNJS}
BIO = {}  # slug -> {lang: html}: la hoja (jugables) o su página de «Quién es quién» (PNJ)


def animos(slug):
    """Variantes de ánimo (tools/animos.py) que ya existen en assets/actores/animos/: {ánimo: ruta} para mr-direccion.moods."""
    d = R / "assets" / "actores" / "animos"
    if not d.exists(): return {}
    out = {}
    for p in sorted(d.glob(f"{slug}-*.webp")):
        animo = p.stem[len(slug) + 1:]
        out[animo] = A(f"actores/animos/{p.name}")
    return out


def actor_flags(slug):
    f = {MOD: {"slug": slug}}
    m = animos(slug)
    if m: f["mr-direccion"] = {"moods": m}
    return f


def token(slug, nombre, disp):
    return {"name": nombre, "displayName": 30, "actorLink": True, "disposition": disp,
            "texture": {"src": A(f"actores/figuras/{slug}.webp"), "scaleX": 1, "scaleY": 1, "fit": "contain"},
            "width": 1, "height": 1, "lockRotation": True, "bar1": {"attribute": "health"}, "displayBars": 20,
            "sight": {"enabled": False}, "ring": {"enabled": False}}


def habilidad(stem, slug, lang):
    s = HAB[stem]
    return {"_id": fid(f"hab:{slug}:{stem}"), "name": s["name"] if lang == "es" else SK_EN.get(stem, stem), "type": "skill", "img": s["img"],
            "system": {**s["system"], "description": s["system"]["description"] if lang == "es" else ""}, "effects": [], "sort": 0, "flags": {}}


def personaje(p, lang):
    slug, carpeta, nombre, clase, vals, salud, heridas, habs = p
    stats = {k: {"value": v, "mod": 0, "min": 0, "max": 99, "label": n, "rollLabel": f"{n} {t}"} for (k, n, t), v in zip(STATS, vals)}
    stats["armor"] = {"value": 0, "mod": 0, "min": 0, "max": 99, "damageReduction": 0, "cover": "none", "label": "Armor", "rollLabel": "Armor Save"}
    return {"_id": ACTOR_ID[slug], "name": nombre, "type": "character", "img": A(f"actores/retratos/{slug}.webp"),
            "system": {"biography": f'<div class="mre-bio">{BIO.get(slug, {}).get(lang, "")}</div>', "class": {"value": CLASE[clase][lang]},
                       "health": {"value": salud, "min": 0, "max": salud, "label": "Health"}, "hits": {"value": 0, "min": 0, "max": heridas, "label": "Wounds"},
                       "stats": stats, "other": {"stress": {"value": 2, "min": 2, "max": 20, "label": "Stress"},
                                                 "resolve": {"value": 0, "min": 0, "max": 15, "label": "Resolve"}, "stressdesc": {"value": ""}}},
            "prototypeToken": token(slug, nombre.split()[0], 1),
            "items": [habilidad(h, slug, lang) for h in habs], "effects": [], "folder": FOLD[carpeta], "sort": 0,
            "ownership": {"default": 0}, "flags": actor_flags(slug)}


def pnj(a, lang):
    slug, carpeta, n_es, n_en, comb, inst, arm, salud, heridas = a
    nombre = n_es if lang == "es" else n_en
    stat = lambda v: {"value": v or 0, "min": 0, "max": 99, "enabled": v is not None}
    return {"_id": ACTOR_ID[slug], "name": nombre, "type": "creature", "img": A(f"actores/retratos/{slug}.webp"),
            "system": {"description": "", "biography": f'<div class="mre-bio">{BIO.get(slug, {}).get(lang, "")}</div>',
                       "health": {"value": salud, "min": 0, "max": salud}, "hits": {"value": 0, "min": 0, "max": heridas},
                       "stats": {"combat": stat(comb), "instinct": stat(inst),
                                 "armor": {"value": arm, "mod": 0, "min": 0, "max": 99, "damageReduction": 0, "cover": "none", "enabled": arm > 0}}},
            "prototypeToken": token(slug, nombre.split(",")[0], -1 if carpeta == "compania" else 0),
            "items": [], "effects": [], "folder": FOLD[carpeta], "sort": 0, "ownership": {"default": 0}, "flags": actor_flags(slug)}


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


def lee(lang, fichero="diarios"):
    """[(clave diario, nombre, [(clave pagina, nombre, lineas)])]"""
    js = []
    for ln in (R / "content" / f"{fichero}-{lang}.md").read_text().splitlines():
        m = re.match(r"^(#{1,2}) (.+?) \{([\w-]+)\}$", ln)
        if m and m.group(1) == "#": js.append((m.group(3), m.group(2), [])); continue
        if m: js[-1][2].append((m.group(3), m.group(2), [])); continue
        if js and js[-1][2]: js[-1][2][-1][2].append(ln)
    return js


PAG = {}
J_AYUDAS = fid("diario:ayudas")
AYUDAS = {1: L("La placa del bote 2", "The lifeboat 2 plate"), 2: L("El móvil de Nadia", "Nadia's phone"),
          3: L("El cuaderno de Arnau", "Arnau's notebook"), 4: L("La acreditación", "The pass"), 5: L("El panel de Bruno", "Bruno's panel"),
          6: L("El expediente", "The file"), 7: L("La pantalla del muelle", "The dock screen"), 8: L("La grabación de Elena", "Elena's recording")}


def ids_paginas():
    for jc, _, ps in lee("es"):
        for pc, _, _ in ps: PAG[pc] = f"JournalEntry.{fid('diario:' + jc)}.JournalEntryPage.{fid('pagina:' + jc + ':' + pc)}"
    for n in AYUDAS: PAG[f"ayuda-{n}"] = f"JournalEntry.{J_AYUDAS}.JournalEntryPage.{fid(f'pagina:ayuda:{n}')}"


def creditos(lang):
    li = lambda xs, t: "".join(f"<li>{t(m)}</li>" for m in xs)
    mus = li(CREDITOS["musica"], lambda m: f"<em>{html.escape(m['titulo'])}</em> — {html.escape(m['autor'])} ({m['licencia']})")
    bib = li(CREDITOS["biblioteca"], lambda m: f"{html.escape(m['titulo'])} — {html.escape(m['autor'])} ({m['licencia']})")
    fre = li(CREDITOS["freesound"], lambda m: f"«{html.escape(m['titulo'])}» — {html.escape(m['autor'])}, Freesound ({m['licencia']})")
    if lang == "es":
        return (f"<p><em>Esclusas de nadie</em> es una aventura original de Manuel Romera Chinchilla (MR-): texto, escenas, el Tambor en 3D, retratos, "
                f"figuras, ayudas y perfiles de los personajes. Es una obra independiente para <strong>Mothership 1.ª edición</strong>; no está afiliada a "
                f"Tuesday Knight Games.</p><h3>Música</h3><ul>{mus}</ul><h3>Efectos</h3><ul>{bib}</ul>"
                f"<h3>El Tambor y los ambientes</h3><p>Hechos a partir de estas grabaciones:</p><ul>{fre}</ul>"
                f"<h3>Voces</h3><p>La Voz, Elena y Marcos: voz sintética (Mónica, macOS), tratada para el módulo.</p>"
                f"<p>Letras: Special Elite (Astigmatic) y Caveat (Impallari Type), licencia SIL Open Font.</p>")
    return (f"<p><em>Nobody's Airlocks</em> is an original adventure by Manuel Romera Chinchilla (MR-): text, scenes, the 3D Drum, portraits, "
            f"figures, handouts and character profiles. It is an independent work for <strong>Mothership 1st edition</strong>, not affiliated with "
            f"Tuesday Knight Games.</p><h3>Music</h3><ul>{mus}</ul><h3>Effects</h3><ul>{bib}</ul>"
            f"<h3>The Drum and the ambiences</h3><p>Made from these recordings:</p><ul>{fre}</ul>"
            f"<h3>Voices</h3><p>The Voice, Elena and Marcos: synthetic voice (Mónica, macOS, in Spanish), processed for the module.</p>"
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
    """Jugables: su hoja (content/hojas-LANG.md). PNJ: su página de «Quién es quién»."""
    for fichero, diario in (("hojas", "hojas"), ("diarios", "personas")):
        for jc, _, ps in lee(lang, fichero):
            if jc != diario: continue
            for pc, _, lineas in ps:
                if lang in BIO.get(pc, {}): continue
                BIO.setdefault(pc, {})[lang] = bloques([l for l in lineas if not l.startswith("@Actor")], lang)


# ---------------------------------------------------------------- audio
ETIQ = {"ventilacion": L("Ventilación", "Ventilation"), "maquinas": L("Máquinas", "Machinery"),
        "sirena": L("Sirena", "Siren"), "escotilla": L("Escotilla", "Hatch"), "volante": L("Volante", "Wheel"),
        "interfono": L("Altavoz", "Speaker"), "latido": L("Latido", "Heartbeat"), "papeles": L("Papeles", "Papers"),
        "disparo": L("Disparo", "Shot"), "golpe": L("Golpe", "Blow"), "trinquete": L("Trinquete: va a girar", "Ratchet: about to turn"),
        "siseo": L("Siseo de gas", "Gas hiss"),
        "voz-1": L("Voz 1 · Bienvenidos", "Voice 1 · Welcome"), "voz-2": L("Voz 2 · Ella les escribió", "Voice 2 · She wrote to you"),
        "voz-3": L("Voz 3 · Doctora Amat", "Voice 3 · Doctor Amat"), "voz-4": L("Voz 4 · Señor Sainz", "Voice 4 · Mr Sainz"),
        "voz-5": L("Voz 5 · Elena abandonó su puesto", "Voice 5 · Elena left her post"), "voz-6": L("Voz 6 · Iria, suba", "Voice 6 · Iria, come up"),
        "grabacion-elena": L("La grabación de Elena", "Elena's recording")}
ICONO = {"ventilacion": "fan", "maquinas": "gears", "sirena": "triangle-exclamation", "escotilla": "circle-dot", "volante": "circle-notch",
         "interfono": "tower-broadcast", "latido": "heart-pulse", "papeles": "file-lines", "disparo": "gun", "golpe": "hand-fist",
         "trinquete": "gear", "siseo": "wind", "grabacion-elena": "record-vinyl", **{f"voz-{n}": "comment-dots" for n in range(1, 7)}}
NOMBRE_MUSICA = {"portada": L("Esclusas de nadie", "Nobody's Airlocks"), "arranque": L("El despertar", "The awakening"),
                 "tension-baja": L("El Tambor", "The Drum"), "tension-alta": L("El muelle", "The dock"), "pico": L("El Foso", "The Pit"),
                 "calma-tensa": L("El memorial", "The memorial"), "final": L("La sala de control", "The control room"), "epilogo": L("Después", "Afterwards"),
                 "motivo-tension": L("Tensión", "Tension"), "motivo-combate": L("Forcejeo", "Struggle"), "motivo-melancolia": L("El Santa Bárbara", "The Santa Bárbara")}
SFX = {"sfx-" + p.stem: f"audio/efectos/{p.name}" for p in sorted((R / "assets/audio/efectos").glob("*.ogg"))}
SFX |= {"sfx-trinquete": "sonido/tambor/trinquete.ogg", "sfx-siseo": "sonido/tambor/siseo.ogg"}
clave_sonido = lambda k: k[4:] if k[:4] in ("sfx-", "amb-") else k


def listas(lang):
    tit = {m["clave"]: m["titulo"] for m in CREDITOS["musica"]}
    def snd(clave, nombre, ruta, repetir, vol, i):
        return {"_id": fid(f"sonido:{clave}"), "name": nombre, "path": A(ruta), "playing": False, "repeat": repetir, "volume": vol,
                "fade": 1500, "sort": i * 100, "flags": {MOD: {"slug": clave}}}
    mus = [snd(k, f"{NOMBRE_MUSICA[k][lang]} — {tit[k]}", f"audio/musica/{k}.ogg", True, 0.5, i) for i, k in enumerate(tit) if not k.startswith("motivo-")]
    mot = [snd(k, f"{NOMBRE_MUSICA[k][lang]} — {tit[k]}", f"audio/musica/{k}.ogg", True, 0.5, i) for i, k in enumerate(tit) if k.startswith("motivo-")]
    amb = [snd(f"amb-{p.stem}", ETIQ[p.stem][lang], f"audio/ambientes/{p.name}", True, 0.35, i) for i, p in enumerate(sorted((R / "assets/audio/ambientes").glob("*.ogg")))]
    efe = [snd(k, ETIQ[clave_sonido(k)][lang], ruta, False, 0.7, i) for i, (k, ruta) in enumerate(SFX.items())]
    voces = sorted((R / "assets/audio/voces").glob("*.ogg"), key=lambda p: p.stem.replace("grabacion", "z"))
    voc = [snd(p.stem, ETIQ[p.stem][lang], f"audio/voces/{p.name}", False, 0.9, i) for i, p in enumerate(voces)]
    n = L(["Música", "Motivos", "Ambientes", "Efectos", "Voces"], ["Music", "Motifs", "Ambiences", "Effects", "Voices"])[lang]
    pl = lambda c, nom, s, i: {"_id": fid(f"lista:{c}"), "name": f"{TITULO[lang][4:]} · {nom}", "mode": -1, "playing": False, "fade": 1500, "sorting": "m",
                               "folder": FOLD["listas"], "sort": i * 100, "sounds": s, "ownership": {"default": 0}, "flags": {MOD: {"slug": c}}}
    return [pl("musica", n[0], mus, 1), pl("motivos", n[1], mot, 2), pl("ambientes", n[2], amb, 3), pl("efectos", n[3], efe, 4), pl("voces", n[4], voc, 5)]


# ---------------------------------------------------------------- escenas
# Las del Tambor llevan de fondo el render de una sala (assets/tambor): imagen de escena -> render de origen.
TAMBOR = {"20-tambor-1": "asientos-luz", "21-tambor-2": "expediente-luz"}
# (slug, imagen, nombre es, nombre en, música, ambiente/efectos/voces, figuras, ayudas, página de lectura)
ESC = [
    ("e00", "00-portada", "Esclusas de nadie", "Nobody's Airlocks", "portada", ["amb-ventilacion"], [], [], "guia"),
    ("e01", "10-memorial", "El memorial de los 31", "The memorial to the 31", "calma-tensa", ["amb-ventilacion", "sfx-latido"], ["marcos"], [1, 2], "recuerdos-1"),
    ("e02", "20-tambor-1", "El Tambor · Los asientos", "The Drum · The seats", "arranque",
     ["amb-maquinas", "voz-1", "voz-2", "sfx-trinquete", "sfx-escotilla", "sfx-volante", "sfx-golpe"], ["marcos", "tomi", "nadia", "gaspar"], [3, 4], "asientos"),
    ("e03", "11-santa-barbara", "El Santa Bárbara", "The Santa Bárbara", "motivo-melancolia", ["sfx-sirena", "sfx-escotilla"], [], [1], "como-recuerdos"),
    ("e04", "21-tambor-2", "El Tambor · El freno", "The Drum · The brake", "tension-baja",
     ["amb-maquinas", "voz-3", "voz-4", "voz-5", "grabacion-elena", "sfx-trinquete", "sfx-siseo"], ["ventura", "pilar", "ocho", "marcos"], [5, 6, 8], "arranque-2"),
    ("e05", "12-control", "La sala de control", "The control room", "final",
     ["amb-ventilacion", "voz-6", "sfx-interfono", "sfx-disparo", "sfx-golpe"], ["marcos", "nadia", "ocho"], [7], "control"),
    ("e06", "13-foso", "El Foso", "The Pit", "pico", ["amb-maquinas", "sfx-trinquete", "sfx-sirena", "sfx-golpe"], ["ocho", "nadia", "marcos"], [], "foso"),
    ("e07", "14-muelle", "El muelle", "The dock", "tension-alta", ["amb-ventilacion", "sfx-escotilla", "sfx-volante", "sfx-sirena"], ["ocho", "nadia"], [7], "salidas"),
    ("e08", "15-despues", "Después", "Afterwards", "epilogo", ["amb-ventilacion", "sfx-papeles"], [], [], "despues-b"),
]
PRIMER = json.load(open(R / "content" / "primer-plano.json")) if (R / "content" / "primer-plano.json").exists() else {}


def fondos_tambor():
    """Copia el render de cada escena del Tambor a assets/escenas con su miniatura (si aún no está, la sala vacía)."""
    for img, src in TAMBOR.items():
        f = R / "assets" / "tambor" / f"{src}.webp"
        if not f.exists(): f = R / "assets" / "tambor" / f"vacia-{src.split('-', 1)[1]}.webp"
        im = Image.open(f).convert("RGB")
        im.save(R / "assets" / "escenas" / f"{img}.webp", quality=88)
        im.thumbnail((400, 400)); im.save(R / "assets" / "escenas" / "thumbs" / f"{img}.webp", quality=80)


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
    for i, (slug, img, n_es, n_en, *_r) in enumerate(ESC):
        nombre = n_es if lang == "es" else n_en
        w, h = Image.open(R / "assets" / "escenas" / f"{img}.webp").size
        mx, my, mw, mh = marca.caja_animada(w, h)
        tile = {"_id": fid(f"tile:{slug}"), "texture": {"src": A("marca/mr-marca.webm"), "scaleX": 1, "scaleY": 1, "tint": "#ffffff", "alphaThreshold": 0,
                                                         "fit": "fill", "anchorX": 0.5, "anchorY": 0.5},
                "x": mx, "y": my, "width": mw, "height": mh, "elevation": 1000, "sort": 0, "rotation": 0, "alpha": 1, "hidden": False, "locked": True,
                "restrictions": {"light": False, "weather": False}, "occlusion": {"mode": 0, "alpha": 0}, "video": {"loop": True, "autoplay": True, "volume": 0}, "flags": {}}
        out.append({"_id": fid(f"escena:{slug}"), "name": f"{i:02d} · {nombre}", "navName": nombre, "active": False, "navigation": True, "navOrder": i,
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
    cue = lambda k: {"label": ETIQ[clave_sonido(k)][lang], "icon": ICONO[clave_sonido(k)], "sound": ref(k)}
    motivos = [("tension", NOMBRE_MUSICA["motivo-tension"], "eye"), ("combate", NOMBRE_MUSICA["motivo-combate"], "hand-fist"),
               ("melancolia", NOMBRE_MUSICA["motivo-melancolia"], "scale-unbalanced")]
    cuenta = L(["Un pulso: la lanzadera iguala presión en el muelle.", "Dos pulsos: la oferta sigue en pie.", "Tres pulsos: Quirós mira el reloj.",
                "Gira el anillo de arriba: la lanzadera se va con la declaración que haya, y vuelve el rojo."],
               ["One pulse: the shuttle equalises pressure at the dock.", "Two pulses: the offer still stands.", "Three pulses: Quirós checks the clock.",
                "The upper ring turns: the shuttle leaves with whatever statement there is, and the red comes back."])
    hitos = [("asientos", L("Son los asientos del bote 2", "They are lifeboat 2's seats")),
             ("anillos", L("El Tambor gira por anillos", "The Drum turns by rings")),
             ("compania", L("El Tambor es de la Compañía", "The Drum belongs to the Company")),
             ("nadia", L("Nadia no escribió los mensajes", "Nadia didn't write the messages")),
             ("marcos", L("Marcos es de la Compañía", "Marcos is the Company's man")),
             ("ocho", L("La caja negra está en Ocho", "The black box is in Ocho")),
             ("elena", L("Lo que dijo Elena", "What Elena said")),
             ("juez", L("El lunes, el juez está comprado", "On Monday, the judge is bought"))]
    moods = [
        {"id": "asustado", "label": "Asustado" if es else "Scared", "icon": "face-grimace"},
        {"id": "combate", "label": "Combate" if es else "Combat", "icon": "hand-fist"},
        {"id": "investigacion", "label": "Investigación" if es else "Investigation", "icon": "magnifying-glass"},
        {"id": "herido", "label": "Herido" if es else "Wounded", "icon": "droplet"},
        {"id": "caido", "label": "Caído" if es else "Downed", "icon": "bed-pulse"},
    ]
    pack = {"schema": 1, "id": MOD, "title": TITULO[lang], "version": VERSION, "author": "Manuel Romera Chinchilla", "license": "MR-",
            "settings": {"fade": 3.5, "moods": moods,
                         "motifs": [{"id": i, "label": l[lang], "icon": c, "music": ref(f"motivo-{i}")} for i, l, c in motivos],
                         "effects": [cue("sfx-trinquete"), cue("sfx-interfono"), cue("sfx-latido")],
                         "markers": {"clocks": [
                             {"id": "cuenta", "label": "Cuenta atrás de la lanzadera" if es else "Shuttle countdown", "segments": 4, "public": True,
                              "announce": True, "phrases": cuenta[lang]}],
                             "milestones": [{"id": k, "label": l[lang], "public": True} for k, l in hitos]}},
            "scenes": []}
    nombres = {a[0]: a[2] for a in PJS} | {a[0]: (a[2] if es else a[3]) for a in PNJS}
    for i, (slug, img, n_es, n_en, mus, cues, figs, ays, lectura) in enumerate(ESC):
        pack["scenes"].append({
            "ref": {"flag": [MOD, "slug", slug]}, "order": i, "name": n_es if es else n_en,
            "reading": {"uuid": PAG[lectura]}, "music": ref(mus), "motifs": None, "cues": [cue(c) for c in cues if not c.startswith("amb-")],
            "ambient": next((ref(c) for c in cues if c.startswith("amb-")), None),
            "figures": [{"ref": {"uuid": f"Actor.{ACTOR_ID[f]}"}, "label": nombres[f].split(",")[0]} for f in figs],
            "handouts": [{"ref": {"uuid": PAG[f"ayuda-{n}"]}, "label": f"{n} · {AYUDAS[n][lang]}"} for n in ays],
            "notes": "", "thumb": A(f"escenas/thumbs/{img}.webp"), "stage": perspectiva.stage(img)})
    json.dump(pack, open(R / "content" / f"direccion-{lang}.json", "w"), ensure_ascii=False, indent=1)
    return pack


DESC = L("<p>Despertáis atados a los asientos del bote salvavidas 2 del Santa Bárbara, dentro del Tambor: un cilindro de salas que gira cada pocos "
         "minutos. Hace seis años salisteis vivos de aquel bote y treinta y una personas no. El lunes declaráis. Alguien quiere saber qué vais a decir. "
         "Dos sesiones para Mothership 1.ª edición: cuatro pregenerados y cinco de recambio, el Tambor en 3D con su panel y lo que ve cada jugador, "
         "diarios, nueve escenas, ocho ayudas, voces, banda sonora e integración con MR- Dirección.</p>",
         "<p>You wake up strapped into the seats of the Santa Bárbara's lifeboat 2, inside the Drum: a cylinder of rooms that turns every few minutes. "
         "Six years ago you got out of that boat alive and thirty-one people didn't. On Monday you testify. Someone wants to know what you'll say. "
         "Two sessions for Mothership 1st edition: four pregenerated characters and five spares, the 3D Drum with its panel and what each player sees, "
         "journals, nine scenes, eight handouts, voices, a soundtrack and MR- Dirección integration.</p>")


def main():
    ids_paginas(); fondos_tambor()
    advs = []
    for lang in ("es", "en"):
        bios(lang)
        acts = [personaje(p, lang) for p in PJS] + [pnj(a, lang) for a in PNJS]
        for k, d in enumerate(acts): d["sort"] = (k + 1) * 100
        advs.append({"_id": fid(f"aventura:{lang}"), "name": TITULO[lang], "img": A("escenas/00-portada.webp"), "sort": len(advs),
                     "caption": "Mothership 1.ª edición" if lang == "es" else "Mothership 1st edition", "description": DESC[lang],
                     "actors": acts, "items": [], "scenes": escenas(lang), "journal": diarios(lang), "playlists": listas(lang), "tables": [],
                     "macros": [], "cards": [], "combats": [], "folders": carpetas(lang), "flags": {MOD: {"version": VERSION, "lang": lang}}})
        direccion(lang)
    (R / "_data").mkdir(exist_ok=True)
    json.dump(advs, open(R / "_data" / "aventura.json", "w"), ensure_ascii=False)
    json.dump({e[0]: PRIMER[e[1]] for e in ESC if e[1] in PRIMER}, open(R / "content" / "primer-plano-escenas.json", "w"), indent=1)
    json.dump({slug: {"moods": animos(slug)} for slug in ACTOR_ID if animos(slug)}, open(R / "content" / "animos.json", "w"), ensure_ascii=False, indent=1)
    a = advs[0]
    print(f"{len(advs)} aventuras · cada una: {len(a['actors'])} actores, {len(a['scenes'])} escenas, {len(a['journal'])} diarios "
          f"({sum(len(j['pages']) for j in a['journal'])} páginas), {sum(len(p['sounds']) for p in a['playlists'])} sonidos")


if __name__ == "__main__":
    main()
