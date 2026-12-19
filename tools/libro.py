#!/usr/bin/env python3
"""Maqueta el libro de Esclusas de nadie (HTML → Chrome headless → PDF A4), en español y en inglés, desde la misma fuente
que el módulo: content/diarios-LANG.md y el arte de assets/. Portada a sangre, créditos e índice con páginas, un capítulo por diario
(01-07 y las hojas) a dos columnas justificadas con guionado, perfiles de Mothership, las ocho ayudas y contraportada.
Salida: docs/pdf/Esclusas-de-nadie.pdf y docs/pdf/Nobodys-Airlocks.pdf
Uso: python3 tools/libro.py"""
import html, json, re, subprocess, sys
from pathlib import Path
import fitz
import pyphen
from PIL import Image

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "tools"))
import foundry as F  # noqa: E402  (lee los diarios y los convierte en HTML con el mismo marcado)

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SAL = R / "docs" / "pdf"; TMP = Path("/Volumes/Datos_Dock/FoundryVTT/Trabajo ESCLUSAS/tmp-libro")
A = R / "assets"; FUENTES = R / "tools" / "fonts"
PAPEL = (0.925, 0.922, 0.902)   # --pa #ecebe6
VERSION = json.loads((R / "module.json").read_text())["version"]
esc = html.escape
NOMBRE = {"es": "Esclusas-de-nadie", "en": "Nobodys-Airlocks"}

# capítulo (clave del diario) -> escena de cabecera
CABECERA = {"antes": "10-memorial", "sesion-1": "20-tambor-1", "sesion-2": "21-tambor-2", "final": "12-control",
            "trampas-y-vacias": "13-foso", "recuerdos": "11-santa-barbara", "personas": "14-muelle", "hojas": "00-portada"}
LAMINAS = {}

TX = {
    "es": dict(sub="Hace seis años salisteis vivos de aquel bote.", pie="Aventura para <b>Mothership 1.ª edición</b> · cuatro pregenerados · dos sesiones",
               indice="Índice", cap="Capítulo", perfiles="Apéndice A · Perfiles", ayudas="Apéndice B · Ayudas para la mesa",
               ayuda="Ayuda", gancho="Despertáis atados a los asientos del bote salvavidas 2 del Santa Bárbara, la plataforma minera donde murieron treinta y una personas. Pero no estáis en el bote: estáis en el Tambor, un cilindro de salas que gira cada pocos minutos. El lunes declaráis ante el juez. Alguien quiere saber qué vais a decir.",
               contra_t="Alguien tiene que quedarse", contra="Una escotilla que hay que sujetar con alguien al otro lado. Una caja de víveres para uno menos. Una grabación de cuarenta y siete segundos que se corta justo al final. Y una mujer educada en una pantalla que nunca dice «muerte»: dice «quedarse».",
               contra2="Aventura de dos sesiones para <b>Mothership 1.ª edición</b>. Tiene módulo para Foundry VTT con el Tambor en 3D, escenas, voces, música, fichas y MR- Dirección.",
               quien="Quién", comb="Combate", inst="Instinto", arm="Armadura", salud="Salud", her="Heridas", no="no lucha",
               nota_perf="Perfiles propios de este módulo, con el formato de criatura de Mothership 1.ª edición. Daño de las armas: el del manual.",
               cred=lambda: (f"<p><b>Historia, texto, arte, maquetación y módulo de Foundry:</b> Manuel Romera Chinchilla (MR-). Edición {VERSION}. "
                             "Imágenes generadas con IA bajo su dirección y firmadas con la marca MR.</p>"
                             "<p>Obra independiente para <i>Mothership</i> 1.ª edición. No está afiliada a Tuesday Knight Games ni cuenta con su respaldo.</p>"
                             "<p>Letras: Special Elite (Astigmatic), Crimson Text (Sebastian Kosch) y Caveat (Impallari Type), licencia SIL Open Font. "
                             "Se permite imprimir y fotocopiar para uso personal.</p>")),
    "en": dict(sub="Six years ago you got out of that boat alive.", pie="An adventure for <b>Mothership 1st edition</b> · four pregenerated characters · two sessions",
               indice="Contents", cap="Chapter", perfiles="Appendix A · Profiles", ayudas="Appendix B · Handouts for the table",
               ayuda="Handout", gancho="You wake up strapped into the seats of lifeboat 2 from the Santa Bárbara, the mining platform where thirty-one people died. But you are not in the boat: you are in the Drum, a cylinder of rooms that turns every few minutes. On Monday you testify before the judge. Someone wants to know what you'll say.",
               contra_t="Someone has to stay", contra="A hatch you have to hold shut with someone on the other side. A crate of supplies for one fewer. A forty-seven-second recording that cuts off right at the end. And a polite woman on a screen who never says \"death\": she says \"stay\".",
               contra2="A two-session adventure for <b>Mothership 1st edition</b>. Comes with a Foundry VTT module with the 3D Drum, scenes, voices, music, sheets and MR- Dirección.",
               quien="Who", comb="Combat", inst="Instinct", arm="Armour", salud="Health", her="Wounds", no="doesn't fight",
               nota_perf="This module's own profiles, in the Mothership 1st edition creature format. Weapon damage: as in the rulebook.",
               cred=lambda: (f"<p><b>Story, text, art, layout and Foundry module:</b> Manuel Romera Chinchilla (MR-). Edition {VERSION}. "
                             "Images generated with AI under his direction and signed with the MR mark.</p>"
                             "<p>An independent work for <i>Mothership</i> 1st edition. Not affiliated with or endorsed by Tuesday Knight Games.</p>"
                             "<p>Typefaces: Special Elite (Astigmatic), Crimson Text (Sebastian Kosch) and Caveat (Impallari Type), SIL Open Font Licence. "
                             "You may print and photocopy it for personal use.</p>")),
}


def enlaces(s, lang):
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?!\w)", r"<em>\1</em>", s)
    s = re.sub(r"@(?:Actor|Pag)\[[\w-]+\]\{(.+?)\}", r"\1", s)
    s = re.sub(r"@Ayuda\[(\d)\]\{(.+?)\}", r"\2", s)
    s = re.sub(r"\b(diario|journal)s? (\d\d)\b", lambda m: ("capítulo " if m.group(1) == "diario" else "chapter ") + str(int(m.group(2))), s)
    return {"Diarios": "Capítulos", "Journals": "Chapters"}.get(s, s)


F.enlaces = enlaces   # bloques() usa la del módulo: en el libro, los enlaces de Foundry pasan a texto


def u(p, ancho=2000):
    """Chrome incrusta los WebP descomprimidos: se pasan a JPEG (o PNG si tienen transparencia) a un tamaño de imprenta."""
    src = p if isinstance(p, Path) else A / p
    out = TMP / "img" / str(src.relative_to(R)).replace("/", "_")
    im = Image.open(src)
    alfa = im.mode in ("RGBA", "LA") and im.getchannel("A").getextrema()[0] < 250
    out = out.with_suffix(".png" if alfa else ".jpg")
    if not out.exists() or out.stat().st_mtime < src.stat().st_mtime:
        out.parent.mkdir(parents=True, exist_ok=True)
        im.thumbnail((ancho, ancho), Image.LANCZOS)
        im.save(out, optimize=True) if alfa else im.convert("RGB").save(out, quality=86, optimize=True)
    return out.as_uri()


def guiona(h, lang):
    g = pyphen.Pyphen(lang="es" if lang == "es" else "en_GB", left=3, right=3)
    def palabra(m):
        w = m.group(0)
        return g.inserted(w, hyphen="­") if len(w) >= 7 and w.islower() else w
    return re.sub(r">([^<]+)<", lambda m: ">" + re.sub(r"[a-záéíóúñüç]+", palabra, m.group(1)) + "<", h)


# ------------------------------------------------------------------ perfiles de mosh
def perfiles(lang):
    t = TX[lang]; filas = []
    for slug, _, n_es, n_en, comb, inst, arm, salud, her in F.PNJS:
        filas.append(f"<tr><td class='quien'>{esc(n_es if lang == 'es' else n_en)}</td><td>{comb if comb is not None else t['no']}</td>"
                     f"<td>{inst if inst is not None else '—'}</td><td>{arm}</td><td>{salud}</td><td>{her}</td></tr>")
    k, tit = t["perfiles"].split(" · ")
    return (f'<section class="cap nueva apendice"><header><p class="kick">{esc(k)}</p><h1>{esc(tit)}</h1></header>'
            f'<p class="nota">{t["nota_perf"]}</p><table class="perfiles"><thead><tr><th>{t["quien"]}</th><th>{t["comb"]}</th><th>{t["inst"]}</th>'
            f'<th>{t["arm"]}</th><th>{t["salud"]}</th><th>{t["her"]}</th></tr></thead><tbody>{"".join(filas)}</tbody></table></section>')


# ------------------------------------------------------------------ capítulos
def quien_es_quien(ps, lang):
    out = []
    for pc, pn, lineas in ps:
        lineas = [l for l in lineas if not l.startswith("@Actor")]
        retrato = A / "actores" / "retratos" / f"{pc}.webp"
        img = f'<img class="retrato" src="{u(retrato, 700)}" alt="">' if retrato.exists() else ""
        out.append(f'<div class="persona">{img}<h2>{esc(pn)}</h2>{guiona(F.bloques(lineas, lang), lang)}</div>')
    return '<div class="cols">' + "".join(out) + "</div>"


def capitulos(lang):
    caps = []
    for jc, nombre, ps in F.lee(lang) + [(jc, f"08 · {n}", ps) for jc, n, ps in F.lee(lang, "hojas")]:
        if jc in ("guia", "ayudas"):
            continue
        num, titulo = nombre.split(" · ", 1)
        if jc in ("personas", "hojas"):
            cuerpo = quien_es_quien(ps, lang)
        else:
            partes = []
            for pc, pn, lineas in ps:
                h = F.bloques(lineas, lang)
                if pn != titulo:
                    h = f"<h2>{esc(pn)}</h2>" + h
                if (jc, pc) in LAMINAS:   # la lámina abre la página que describe
                    e_, c_es, c_en = LAMINAS[(jc, pc)]
                    partes.append(f'<figure class="ancha"><img src="{u(f"escenas/{e_}.webp")}" alt=""><figcaption>{esc(c_es if lang == "es" else c_en)}</figcaption></figure>')
                partes.append(f'<div class="cols">{guiona(h, lang)}</div>')
            cuerpo = "".join(partes)
        cab = CABECERA.get(jc)
        img = f'<img class="cabecera" src="{u(f"escenas/{cab}.webp")}" alt="">' if cab else ""
        caps.append({"id": jc, "titulo": titulo, "html": f'<section class="cap nueva" id="{jc}">{img}<header><p class="kick">{TX[lang]["cap"]} {int(num)}</p>'
                     f'<h1>{esc(titulo)}</h1></header>{cuerpo}</section>'})
    return caps


def ayudas(lang):
    t = TX[lang]
    return "".join(f'<section class="pag ayuda"><p class="kick">{esc(t["ayudas"])}</p><h1>{t["ayuda"]} {n} · {esc(F.AYUDAS[n][lang])}</h1>'
                   f'<img src="{u(f"ayudas/ayuda-{n}-{lang}.webp", 1536)}" alt=""></section>' for n in F.AYUDAS)


def ancla(lang, clave):
    """Título grande por el que se busca la página del apéndice en el PDF."""
    return TX[lang][clave].split(" · ")[1] if clave == "perfiles" else f'{TX[lang]["ayuda"]} 1 · {F.AYUDAS[1][lang]}'


def documento(lang, pags=None):
    pags = pags or {}; t = TX[lang]
    css = (R / "tools" / "libro.css").read_text().replace("FUENTES/", FUENTES.as_uri() + "/").replace("ASSETS/", A.as_uri() + "/")
    caps = capitulos(lang)
    indice = "".join(f'<li><span>{i + 1}</span><b>{esc(c["titulo"])}</b><i>{pags.get(c["titulo"], "")}</i></li>' for i, c in enumerate(caps))
    for clave in ("perfiles", "ayudas"):
        k, tit = t[clave].split(" · ")
        indice += f'<li><span>{k.split()[-1]}</span><b>{esc(tit)}</b><i>{pags.get(ancla(lang, clave), "")}</i></li>'
    logo = u(FUENTES / "mr-logo-marfil.png", 600)
    titulo = F.TITULO[lang].replace("MR- ", "")
    return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><title>{esc(titulo)}</title><style>{css}</style></head><body>
<section class="portada"><img src="{u("escenas/00-portada.webp", 2560)}" alt=""><div class="titulo"><h1>{esc(titulo)}</h1><p>{esc(t["sub"])}</p></div>
<div class="pie"><span>{t["pie"]}</span><img src="{logo}" alt="MR"></div></section>
<section class="pag creditos"><p class="gancho">{esc(t["gancho"])}</p><h2>{t["indice"]}</h2><ol class="indice">{indice}</ol><div class="cred">{t["cred"]()}</div></section>
{"".join(c["html"] for c in caps)}
{perfiles(lang)}
{ayudas(lang)}
<section class="contra"><img src="{u("escenas/15-despues.webp", 2560)}" alt=""><div><h2>{esc(t["contra_t"])}</h2><p>{esc(t["contra"])}</p><p>{t["contra2"]}</p>
<img class="logo" src="{logo}" alt="MR"></div></section>
</body></html>"""


def imprime(h, nombre):
    TMP.mkdir(parents=True, exist_ok=True); SAL.mkdir(parents=True, exist_ok=True)
    f = TMP / f"{nombre}.html"; f.write_text(h, encoding="utf-8")
    pdf = SAL / f"{nombre}.pdf"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files", "--virtual-time-budget=30000",
                    f"--print-to-pdf={pdf}", f.as_uri()], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    d = fitz.open(pdf)
    for p in d:   # papel a sangre por debajo: Chrome deja los márgenes en blanco
        p.draw_rect(p.rect, color=None, fill=PAPEL, overlay=False)
    tmp = pdf.with_suffix(".tmp.pdf"); d.save(tmp, garbage=3, deflate=True); d.close(); tmp.replace(pdf)
    return pdf


def paginas(pdf, titulos):
    d = fitz.open(pdf); res = {}
    for i, p in enumerate(d):
        for b in p.get_text("dict")["blocks"]:
            for ln in b.get("lines", []):
                if not ln["spans"] or max(sp["size"] for sp in ln["spans"]) < 20:
                    continue
                txt = " ".join("".join(sp["text"] for sp in ln["spans"]).replace("­", "").split()).lower()
                for t in titulos:
                    if len(txt) > 3 and t.lower().startswith(txt) and t not in res:
                        res[t] = i + 1
    return res


if __name__ == "__main__":
    F.ids_paginas()
    for lang in ("es", "en"):
        titulos = [c["titulo"] for c in capitulos(lang)] + [ancla(lang, k) for k in ("perfiles", "ayudas")]
        pdf = imprime(documento(lang), NOMBRE[lang])
        pag = paginas(pdf, titulos)
        pdf = imprime(documento(lang, pag), NOMBRE[lang])
        d = fitz.open(pdf)
        toc = [[1, t, pag[t]] for t in titulos if t in pag]
        if toc:
            d.set_toc(toc)
            tmp = pdf.with_suffix(".toc.pdf")
            d.save(tmp, garbage=3, deflate=True)
            d.close()
            tmp.replace(pdf)
        else:
            d.close()
        print(pdf.name, fitz.open(pdf).page_count, "páginas", f"{len(toc)} marcadores", f"{pdf.stat().st_size / 1e6:.1f} MB")
