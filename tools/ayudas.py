#!/usr/bin/env python3
"""Las ocho ayudas, en es y en, sobre los fondos de Codex (assets/ayudas/fondos) -> assets/ayudas/ayuda-N-LANG.webp
Letra: Special Elite (impreso, Astigmatic) y Caveat (a mano, Impallari Type), ambas OFL. Uso: python3 tools/ayudas.py"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, "/Volumes/Datos_Dock/FoundryVTT/Trabajo LOGO/marca")
import marca  # noqa: E402
MAQ, MANO = str(R / "assets/fonts/SpecialElite-Regular.ttf"), str(R / "assets/fonts/Caveat-Regular.ttf")
TINTA, BOLI, LAPIZ, FOSFORO = (30, 30, 34), (28, 52, 140), (48, 48, 54), (140, 255, 150)

# fondo, caja (x0, y0, x1), tinta, [(estilo, texto)]; opcional: caja2 (segunda columna, se salta a ella con ("|", "")),
# tapa (x0, y0, x1, y1, rgba: un recuadro encima del fondo antes de escribir), escala.
# estilo: t título · t2 subtítulo · p párrafo · u párrafo subrayado · m a mano · f firma a mano (derecha) · l lista · r fila · e espacio
#         | salta a la segunda columna · anillo dibuja a lápiz el croquis de Arnau (3×3 con el centro tachado)
GRABADO, PANTALLA_OSCURA = (58, 40, 16), (6, 20, 12, 235)
MOVIL = (232, 236, 240)
AYUDAS = {
 1: {"fondo": "placa", "caja": (150, 600, 874), "tinta": GRABADO, "escala": 1.25, "es": [
   ("t", "BOTE SALVAVIDAS 2"), ("t2", "PLATAFORMA SANTA BÁRBARA"), ("e", ""), ("t2", "CAPACIDAD 9 PLAZAS"), ("t2", "REVISIÓN 04/11")],
  "en": [
   ("t", "LIFEBOAT 2"), ("t2", "SANTA BÁRBARA PLATFORM"), ("e", ""), ("t2", "CAPACITY 9 SEATS"), ("t2", "INSPECTED 04/11")]},
 2: {"fondo": "movil", "caja": (270, 320, 750), "tinta": MOVIL, "tapa": (240, 280, 785, 1150, PANTALLA_OSCURA), "escala": 0.92, "es": [
   ("t2", "▮ 9 %   ·   Mensajes enviados"), ("e", ""),
   ("r", "Para: Iria Lago · 21:40"), ("r", "Para: Darío Fuentes · 21:40"), ("r", "Para: Celia Amat · 21:40"), ("r", "Para: Bruno Sainz · 21:40"), ("e", ""),
   ("p", "«Te espero en el memorial de los 31, a las diez. Necesito oírlo de ti. — Nadia»"), ("e", ""),
   ("t2", "Registro del terminal"), ("r", "19:00 · Bloqueado"), ("r", "07:12 · Desbloqueado (huella)")],
  "en": [
   ("t2", "▮ 9%   ·   Sent messages"), ("e", ""),
   ("r", "To: Iria Lago · 21:40"), ("r", "To: Darío Fuentes · 21:40"), ("r", "To: Celia Amat · 21:40"), ("r", "To: Bruno Sainz · 21:40"), ("e", ""),
   ("p", "\"I'll be waiting at the memorial to the 31, at ten. I need to hear it from you. — Nadia\""), ("e", ""),
   ("t2", "Device log"), ("r", "19:00 · Locked"), ("r", "07:12 · Unlocked (fingerprint)")]},
 3: {"fondo": "cuaderno", "caja": (100, 230, 480), "caja2": (565, 230, 955), "tinta": LAPIZ, "escala": 0.62, "es": [
   ("m", "1. Nos despertaron en unos asientos. Éramos once, todos del bote 1. Sole dice que los asientos no son los nuestros: que son del bote 2, que los reconoce. No sé por qué nos sientan en el bote de otros."),
   ("e", ""), ("m", "2. Las salas se mueven. No todas. Las del medio no."), ("anillo", ""),
   ("m", "Las demás dan vueltas alrededor, como el carrusel de la feria. Si os perdéis, buscad la de la flecha en el techo."),
   ("m", "abajo >>   medio <<   arriba >>"),
   ("|", ""),
   ("m", "El grave siempre; el medio, cada dos graves; el agudo…"), ("e", ""),
   ("m", "3. Alguien ha pintado encima de los rótulos. Debajo pone PROPIEDAD DE. No puedo leer de quién. Nombres pintados en las puertas de mi anillo: LAGO dos salas más allá de la mía, FUENTES cuatro. No sé quiénes son. No son de los nuestros."),
   ("e", ""), ("m", "4. Íñigo dice que es Dios. Gaspar dice que si cuentas los golpes no te pilla. Yo ya no cuento. Si leéis esto, contad vosotros.")],
  "en": [
   ("m", "1. They woke us in some seats. There were eleven of us, all from lifeboat 1. Sole says the seats aren't ours: they're from lifeboat 2, she recognises them. I don't know why they sit us in someone else's boat."),
   ("e", ""), ("m", "2. The rooms move. Not all of them. The middle ones don't."), ("anillo", ""),
   ("m", "The rest go round, like the merry-go-round at the fair. If you get lost, look for the one with the arrow in the ceiling."),
   ("m", "bottom >>   middle <<   top >>"),
   ("|", ""),
   ("m", "The low one always; the middle one, every two lows; the high one…"), ("e", ""),
   ("m", "3. Someone has painted over the signs. Underneath it says PROPERTY OF. I can't read whose. Names painted on the doors in my ring: LAGO two rooms past mine, FUENTES four. I don't know who they are. They're not ours."),
   ("e", ""), ("m", "4. Íñigo says it's God. Gaspar says if you count the blows it won't get you. I don't count anymore. If you're reading this, you count.")]},
 4: {"fondo": "tarjeta", "caja": (130, 330, 894), "tinta": TINTA, "escala": 1.3, "es": [
   ("t2", "MANTENIMIENTO"), ("e", ""), ("t", "UNIDAD T-3"), ("t2", "ACCESO NIVEL 2"), ("e", ""), ("e", ""), ("t", "Toño Ruiz")],
  "en": [
   ("t2", "MAINTENANCE"), ("e", ""), ("t", "UNIT T-3"), ("t2", "ACCESS LEVEL 2"), ("e", ""), ("e", ""), ("t", "Toño Ruiz")]},
 5: {"fondo": "panel", "caja": (120, 175, 900), "tinta": FOSFORO, "tapa": (95, 150, 930, 505, PANTALLA_OSCURA), "escala": 0.82, "es": [
   ("t2", "SAINZ, BRUNO"), ("r", "DEUDA FAMILIAR TITULADA A: SAINZ, LUCÍA · SAINZ, MARTA"), ("t", "41.300 CR"),
   ("r", "CANCELAR: MANTENGA CERRADA LA ESCOTILLA C HASTA EL PRÓXIMO CICLO SUPERIOR.  [ ]")],
  "en": [
   ("t2", "SAINZ, BRUNO"), ("r", "FAMILY DEBT TITLED TO: SAINZ, LUCÍA · SAINZ, MARTA"), ("t", "41,300 CR"),
   ("r", "CANCEL: KEEP HATCH C CLOSED UNTIL THE NEXT UPPER CYCLE.  [ ]")]},
 6: {"fondo": "pantalla", "caja": (120, 205, 904), "tinta": FOSFORO, "escala": 0.8, "es": [
   ("t2", "1 · REGISTRO DE ALARMAS · SANTA BÁRBARA"),
   ("r", "14:02 PRESIÓN BAJA MÓDULO 3"), ("r", "14:02 ALARMA GENERAL"), ("r", "14:09 ALARMA SILENCIADA (MANUAL · PUESTO SUPERVISOR)"), ("r", "17:11 FALLO ESTRUCTURAL MÓDULO 3"),
   ("e", ""), ("t2", "2 · DECLARACIÓN PROPUESTA (4 COPIAS)"),
   ("p", "«Yo, [NOMBRE], declaro que el día de los hechos la ingeniera jefe Elena Ibarra abandonó su puesto y desatendió los procedimientos de evacuación…»"),
   ("e", ""), ("t2", "3 · PAGOS"), ("r", "Ordenante: filial de la Compañía"), ("r", "Destinatario: juez de la investigación"), ("r", "Concepto: «asesoría» · último: hace 14 días")],
  "en": [
   ("t2", "1 · ALARM LOG · SANTA BÁRBARA"),
   ("r", "14:02 LOW PRESSURE MODULE 3"), ("r", "14:02 GENERAL ALARM"), ("r", "14:09 ALARM SILENCED (MANUAL · SUPERVISOR STATION)"), ("r", "17:11 STRUCTURAL FAILURE MODULE 3"),
   ("e", ""), ("t2", "2 · PROPOSED STATEMENT (4 COPIES)"),
   ("p", "\"I, [NAME], declare that on the day of the events chief engineer Elena Ibarra abandoned her post and neglected the evacuation procedures…\""),
   ("e", ""), ("t2", "3 · PAYMENTS"), ("r", "Payer: Company subsidiary"), ("r", "Payee: inquiry judge"), ("r", "Description: \"consultancy\" · latest: 14 days ago")]},
 7: {"fondo": "pantalla", "caja": (110, 200, 914), "tinta": FOSFORO, "escala": 1.0, "es": [
   ("t2", "MUELLE · CÁMARA 1"), ("e", ""), ("r", "LANZADERA DE LA COMPAÑÍA · EN APROXIMACIÓN"), ("r", "ATRAQUE PREVISTO: 00:11:40"), ("e", ""), ("e", ""),
   ("t", "FRENO DE MANTENIMIENTO"), ("t2", "FOSO · NIVEL 2"), ("e", ""), ("r", "SUJETAR DURANTE EL TRABAJO"), ("r", "LIBERAR = REANUDAR GIRO")],
  "en": [
   ("t2", "DOCK · CAMERA 1"), ("e", ""), ("r", "COMPANY SHUTTLE · ON APPROACH"), ("r", "EXPECTED DOCKING: 00:11:40"), ("e", ""), ("e", ""),
   ("t", "MAINTENANCE BRAKE"), ("t2", "PIT · LEVEL 2"), ("e", ""), ("r", "HOLD DURING WORK"), ("r", "RELEASE = RESUME ROTATION")]},
 8: {"fondo": "contrato", "caja": (130, 190, 920), "tinta": TINTA, "escala": 1.0, "es": [
   ("t2", "CAJA NEGRA · CONSOLA 3 · SANTA BÁRBARA"), ("t2", "Transcripción (47 s)"), ("e", ""),
   ("p", "ELENA: Consola tres, sigo aquí. Ventilo el módulo tres. Tengo… cuatro minutos de presión."),
   ("p", "(Al fondo, otra voz, baja, al teléfono: «Sí. Silenciada. No, el envío sale. Entendido, señora Quirós».)"),
   ("p", "ELENA: Bote dos. Bote dos, Iria, ¿me oyes? Cierra ya. Cierra aunque venga gente. Si no cierras, no sale nadie. ¡Cierra!"),
   ("p", "(Un golpe de metal.)"),
   ("p", "ELENA: …Bien. Bien hecho. Ahora escúchame. Cuando salgáis… diles que no fue culpa suya. Diles que…"),
   ("p", "(Fin.)")],
  "en": [
   ("t2", "BLACK BOX · CONSOLE 3 · SANTA BÁRBARA"), ("t2", "Transcript (47 s)"), ("e", ""),
   ("p", "ELENA: Console three, I'm still here. Venting module three. I've got… four minutes of pressure."),
   ("p", "(In the background, another voice, low, on the phone: \"Yes. Silenced. No, the shipment goes. Understood, Ms Quirós\".)"),
   ("p", "ELENA: Boat two. Boat two, Iria, can you hear me? Close it now. Close it even if people are coming. If you don't close, nobody gets out. Close it!"),
   ("p", "(A blow of metal.)"),
   ("p", "ELENA: …Good. Well done. Now listen to me. When you get out… tell them it wasn't their fault. Tell them…"),
   ("p", "(End.)")]},
}
ESTILO = {"t": (MAQ, 50, 1.2, "c"), "t2": (MAQ, 32, 1.35, "c"), "p": (MAQ, 31, 1.4, "l"), "u": (MAQ, 31, 1.4, "l"), "m": (MANO, 62, 1.15, "l"),
          "f": (MANO, 54, 1.2, "r"), "l": (MAQ, 36, 1.3, "l"), "r": (MAQ, 34, 1.35, "l"), "e": (MAQ, 26, 1, "l")}


def envuelve(d, texto, fuente, ancho):
    lineas, linea = [], ""
    for w in texto.split():
        prueba = (linea + " " + w).strip()
        if d.textlength(prueba, font=fuente) <= ancho: linea = prueba
        else: lineas.append(linea); linea = w
    return lineas + [linea] if linea else lineas


def croquis(d, x, y, tinta, c=46):
    """El dibujo de Arnau: un cuadrado de 3×3 con el centro tachado y «QUIETO»."""
    x += 30; y += 10
    for i in range(4):
        d.line([(x, y + i * c), (x + 3 * c, y + i * c)], fill=tinta, width=3); d.line([(x + i * c, y), (x + i * c, y + 3 * c)], fill=tinta, width=3)
    d.line([(x + c, y + c), (x + 2 * c, y + 2 * c)], fill=tinta, width=3); d.line([(x + 2 * c, y + c), (x + c, y + 2 * c)], fill=tinta, width=3)
    d.text((x + 3 * c + 18, y + c * 1.1), "QUIETO" if tinta == LAPIZ and IDIOMA[0] == "es" else "STILL", font=ImageFont.truetype(MANO, 40), fill=tinta)
    return y + 3 * c + 30


IDIOMA = ["es"]


def pinta(n, lang):
    IDIOMA[0] = lang
    a = AYUDAS[n]; im = Image.open(R / f"assets/ayudas/fondos/{a['fondo']}.webp").convert("RGB"); d = ImageDraw.Draw(im)
    if "tapa" in a:
        capa = Image.new("RGBA", im.size, (0, 0, 0, 0)); *caja, color = a["tapa"]
        ImageDraw.Draw(capa).rounded_rectangle(caja, 18, fill=color); im = Image.alpha_composite(im.convert("RGBA"), capa).convert("RGB"); d = ImageDraw.Draw(im)
    x0, y, x1 = a["caja"]; tinta = a["tinta"]
    for est, texto in a[lang]:
        if est == "|": x0, y, x1 = a["caja2"]; continue
        if est == "anillo": y = croquis(d, x0, y, tinta); continue
        fam, tam, interl, al = ESTILO[est]; tam = round(tam * a.get("escala", 1)); f = ImageFont.truetype(fam, tam)
        if est == "e": y += tam; continue
        sangria = 34 if est == "l" else 0
        for i, ln in enumerate(envuelve(d, texto, f, x1 - x0 - sangria)):
            w = d.textlength(ln, font=f)
            x = {"l": x0 + sangria, "c": (x0 + x1 - w) / 2, "r": x1 - w}[al]
            if est == "l" and i == 0: d.text((x0, y), "•", font=f, fill=tinta)
            d.text((x, y), ln, font=f, fill=tinta)
            if est == "u": d.line([(x, y + tam * 1.12), (x + w, y + tam * 1.12 + (2 if i % 2 else -1))], fill=BOLI, width=3)
            y += tam * interl
        y += tam * (0.5 if est in ("l", "r", "p", "u") else 0.35)
    if y > a.get("limite", {"pantalla": 1180, "movil": 1130, "panel": 520, "placa": 960, "cuaderno": 1330}.get(a["fondo"], 1420)): print(f"AVISO: ayuda {n} {lang} se sale ({y:.0f})")
    im = marca.esquina(im)
    im.save(R / f"assets/ayudas/ayuda-{n}-{lang}.webp", "WEBP", quality=88)


if __name__ == "__main__":
    for p in (R / "assets/ayudas").glob("ayuda-*.webp"): p.unlink()
    for n in AYUDAS:
        for lang in ("es", "en"): pinta(n, lang)
    print("ayudas:", sorted(p.name for p in (R / "assets/ayudas").glob("ayuda-*.webp")))
