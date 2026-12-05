#!/usr/bin/env python3
"""Las seis ayudas, en es y en, sobre los fondos de Codex (assets/ayudas/fondos) -> assets/ayudas/ayuda-N-LANG.webp
Letra: Special Elite (impreso, Astigmatic) y Caveat (a mano, Impallari Type), ambas OFL. Uso: python3 tools/ayudas.py"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, "/Volumes/Datos_Dock/FoundryVTT/Trabajo LOGO/marca")
import marca  # noqa: E402
MAQ, MANO = str(R / "assets/fonts/SpecialElite-Regular.ttf"), str(R / "assets/fonts/Caveat-Regular.ttf")
TINTA, BOLI, LAPIZ, FOSFORO = (30, 30, 34), (28, 52, 140), (48, 48, 54), (140, 255, 150)

# fondo, caja (x0, y0, x1), tinta, [(estilo, texto)]
# estilo: t título · t2 subtítulo · p párrafo · u párrafo subrayado a bolígrafo · m a mano · f firma a mano (derecha) · l lista · r fila · e espacio
AYUDAS = {
 1: {"fondo": "formulario", "caja": (100, 200, 924), "tinta": TINTA, "escala": 1.4, "es": [
   ("t2", "COMPAÑÍA PORTUARIA LONJA"), ("t", "TOLVA · ORDEN DE INGRESO"), ("e", ""),
   ("r", "Preso n.º ________"), ("r", "Motivo: impago (expediente ____)"), ("r", "Tipo: TRASLADO ADMINISTRATIVO"),
   ("r", "Régimen: EVALUACIÓN"), ("r", "Autoriza: EC-7"), ("e", ""),
   ("p", "No requiere visto bueno de la jefatura de guardia."), ("e", ""), ("e", ""),
   ("p", "Sello: ________  Hora: __:__")],
  "en": [
   ("t2", "EXCHANGE PORT COMPANY"), ("t", "HOPPER · ADMISSION ORDER"), ("e", ""),
   ("r", "Prisoner no. ________"), ("r", "Reason: default (file ____)"), ("r", "Type: ADMINISTRATIVE TRANSFER"),
   ("r", "Regime: EVALUATION"), ("r", "Authorised by: BE-7"), ("e", ""),
   ("p", "Does not require approval from the head of the guard."), ("e", ""), ("e", ""),
   ("p", "Stamp: ________  Time: __:__")]},
 2: {"fondo": "tarjeta", "caja": (110, 170, 914), "tinta": TINTA, "escala": 1.22, "es": [
   ("t", "¿Por qué caíste en impago?"), ("e", ""),
   ("r", "1 · Pagaste el tratamiento de alguien."),
   ("r", "2 · Te negaste a firmar un turno doble en el muelle 7 y perdiste un mes de sueldo."),
   ("r", "3 · Denunciaste un fallo de seguridad y te sancionaron."),
   ("r", "4 · Apostaste y perdiste."),
   ("r", "5 · Escondiste en tu camarote a alguien buscado y te multaron."),
   ("r", "6 · Te robaron la paga y no lo denunciaste."), ("e", ""),
   ("p", "Tira 1d6, sin repetir. Es lo que la Compañía sabe de ti.")],
  "en": [
   ("t", "Why did you default?"), ("e", ""),
   ("r", "1 · You paid for someone's treatment."),
   ("r", "2 · You refused to sign a double shift at dock 7 and lost a month's pay."),
   ("r", "3 · You reported a safety fault and were sanctioned."),
   ("r", "4 · You gambled and lost."),
   ("r", "5 · You hid someone wanted in your cabin and were fined."),
   ("r", "6 · Your pay was stolen and you didn't report it."), ("e", ""),
   ("p", "Roll 1d6, no repeats. It is what the Company knows about you.")]},
 3: {"fondo": "contrato", "caja": (130, 190, 920), "tinta": TINTA, "escala": 1.17, "es": [
   ("t2", "CONTRATO DE TRABAJO · ESTACIÓN LONJA"), ("t2", "Condiciones generales (pág. 14 de 22)"), ("e", ""),
   ("p", "31.3. El Trabajador autoriza a la Compañía a descontar de su salario las cantidades adeudadas en concepto de alojamiento, "
         "manutención, aire y equipo, según la tarifa vigente en cada momento."),
   ("u", "31.4. En caso de impago superior a treinta días, el Trabajador acepta su traslado a régimen de evaluación conductual en entorno "
         "controlado, cuyos resultados serán propiedad de la Compañía a todos los efectos, incluida su cesión a terceros."),
   ("p", "31.5. Las deudas no satisfechas a la extinción del contrato se transmitirán a los herederos del Trabajador."),
   ("e", ""), ("m", "«a terceros»")],
  "en": [
   ("t2", "EMPLOYMENT CONTRACT · EXCHANGE STATION"), ("t2", "General terms (p. 14 of 22)"), ("e", ""),
   ("p", "31.3. The Worker authorises the Company to deduct from their wages any sums owed for lodging, board, air and equipment, "
         "at the rate in force at any given time."),
   ("u", "31.4. In the event of default exceeding thirty days, the Worker accepts transfer to a regime of behavioural evaluation in a "
         "controlled environment, the results of which shall be the property of the Company for all purposes, including transfer to third parties."),
   ("p", "31.5. Debts unpaid at the termination of the contract shall pass to the Worker's heirs."),
   ("e", ""), ("m", "\"to third parties\"")]},
 4: {"fondo": "nota", "caja": (120, 330, 904), "tinta": LAPIZ, "escala": 1.45, "es": [
   ("m", "EC-7 = Evaluación Conductual, sección 7."), ("e", ""),
   ("m", "Venden lo que hacemos."), ("m", "Aseguradoras. Contratistas."), ("e", ""),
   ("m", "Busca la sala sin ciclo.")],
  "en": [
   ("m", "BE-7 = Behavioural Evaluation, section 7."), ("e", ""),
   ("m", "They sell what we do."), ("m", "Insurers. Contractors."), ("e", ""),
   ("m", "Look for the room with no cycle.")]},
 5: {"fondo": "pantalla", "caja": (110, 170, 914), "tinta": FOSFORO, "es": [
   ("t2", "● REC   CAM 4-02   EC-7"), ("e", ""), ("e", ""), ("e", ""),
   ("t", "SUJETO 3, MÓDULO 4:"), ("t", "INICIO DE PRUEBA"), ("e", ""), ("e", ""),
   ("t2", "PERFIL TOLVA · PULSO 112 · REGISTRO ACTIVO")],
  "en": [
   ("t2", "● REC   CAM 4-02   BE-7"), ("e", ""), ("e", ""), ("e", ""),
   ("t", "SUBJECT 3, MODULE 4:"), ("t", "TEST START"), ("e", ""), ("e", ""),
   ("t2", "HOPPER PROFILE · PULSE 112 · RECORDING")]},
 6: {"fondo": "pantalla", "caja": (110, 160, 914), "tinta": FOSFORO, "es": [
   ("t", "PERFIL TOLVA"), ("t2", "Sujeto n.º ___ · Motivo de impago: ___"), ("e", ""),
   ("r", "Situación 1 (módulo, elección): ___"), ("r", "Situación 2: ___"), ("r", "Situación 3: ___"), ("r", "Situación 4: ___"),
   ("r", "Situación 5 (verdad): pendiente"), ("e", ""),
   ("r", "Lealtad __/10 · Obediencia __/10 · Sacrificable __/10"),
   ("r", "Comentario del evaluador: «___»"), ("e", ""),
   ("t2", "Puja actual: ___ créditos · Comprador: CTR-118")],
  "en": [
   ("t", "HOPPER PROFILE"), ("t2", "Subject no. ___ · Reason for default: ___"), ("e", ""),
   ("r", "Situation 1 (module, choice): ___"), ("r", "Situation 2: ___"), ("r", "Situation 3: ___"), ("r", "Situation 4: ___"),
   ("r", "Situation 5 (truth): pending"), ("e", ""),
   ("r", "Loyalty __/10 · Obedience __/10 · Expendable __/10"),
   ("r", "Evaluator's comment: \"___\""), ("e", ""),
   ("t2", "Current bid: ___ credits · Buyer: CTR-118")]},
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


def pinta(n, lang):
    a = AYUDAS[n]; im = Image.open(R / f"assets/ayudas/fondos/{a['fondo']}.webp").convert("RGB"); d = ImageDraw.Draw(im)
    x0, y, x1 = a["caja"]; tinta = a["tinta"]
    for est, texto in a[lang]:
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
    if y > a.get("limite", 1180 if a["fondo"] == "pantalla" else 1420): print(f"AVISO: ayuda {n} {lang} se sale ({y:.0f})")
    im = marca.esquina(im)
    im.save(R / f"assets/ayudas/ayuda-{n}-{lang}.webp", "WEBP", quality=88)


if __name__ == "__main__":
    for p in (R / "assets/ayudas").glob("ayuda-*.webp"): p.unlink()
    for n in AYUDAS:
        for lang in ("es", "en"): pinta(n, lang)
    print("ayudas:", sorted(p.name for p in (R / "assets/ayudas").glob("ayuda-*.webp")))
