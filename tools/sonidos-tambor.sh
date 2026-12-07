#!/bin/bash
# Sonidos del Tambor a partir de grabaciones CC0 de Freesound (fuentes en Trabajo ESCLUSAS/audio-fuentes/freesound):
#   trinquete.mp3 = 375709 «Ratchet» (sgossner) · prensa.mp3 = 668993 «single big impact, industrial press» (vestibule-door)
#   impacto.mp3 = 879267 «Metal Impact» (Qvantor) · arrastre.mp3 = 530075 «Metal Scrape» (magnuswaker)
#   vapor.mp3 = 453462 «industrial steam pipes hiss hum» (kyles)
# golpe-{tono}-{altura}: el giro de una planta (impacto + prensa, afinado por tono) oído desde debajo, encima o dentro
# (alrededor lleva además el arrastre de la sala que se desliza). Uso: tools/sonidos-tambor.sh
set -euo pipefail
F="/Volumes/Datos_Dock/FoundryVTT/Trabajo ESCLUSAS/audio-fuentes/freesound"
cd "$(dirname "$0")/../assets/sonido/tambor"
ogg() { local out="${@: -1}"; ffmpeg -loglevel error -y "${@:1:$#-1}" -ar 48000 -ac 1 -c:a libopus -b:a 112k "$out"; }
NORM="loudnorm=I=-16:TP=-1.5:LRA=11"
ogg -ss 1.8 -t 2.6 -i "$F/trinquete.mp3" -af "afade=t=in:d=0.05,afade=t=out:st=2.3:d=0.3,$NORM" trinquete.ogg
for par in grave:0.55 medio:0.8 agudo:1.15; do tono=${par%%:*}; k=${par##*:}
  BASE="[0]asetrate=44100*$k,aresample=48000[i];[1]asetrate=44100*$k,aresample=48000,volume=0.8[p];[i][p]amix=inputs=2:normalize=0:duration=longest,atrim=0:5,afade=t=out:st=3.5:d=1.5"
  ogg -i "$F/impacto.mp3" -i "$F/prensa.mp3" -filter_complex "$BASE,lowpass=f=450,volume=0.8,$NORM,volume=-6dB" golpe-$tono-debajo.ogg
  ogg -i "$F/impacto.mp3" -i "$F/prensa.mp3" -filter_complex "$BASE,lowpass=f=900,aecho=0.8:0.7:70|160:0.4|0.25,$NORM,volume=-4dB" golpe-$tono-encima.ogg
  ogg -i "$F/impacto.mp3" -i "$F/prensa.mp3" -i "$F/arrastre.mp3" -filter_complex \
    "$BASE[g];[2]asetrate=44100*0.6,aresample=48000,atempo=0.7,adelay=350,volume=0.7[a];[g][a]amix=inputs=2:normalize=0:duration=longest,$NORM" golpe-$tono-alrededor.ogg
done
ogg -ss 10 -t 4 -i "$F/vapor.mp3" -af "highpass=f=1500,afade=t=in:d=0.8,afade=t=out:st=2.8:d=1.2,$NORM,volume=-6dB" siseo.ogg

# Ambientes en bucle sin hueco, de la misma grabación de vapor (los de la Biblioteca eran síntesis):
# ventilación, y máquinas (la misma, más de una octava abajo). El final se funde con el principio.
A=../../audio/ambientes; mkdir -p $A
for par in ventilacion:"highpass=f=120,lowpass=f=2500" maquinas:"asetrate=44100*0.45,aresample=48000,lowpass=f=600"; do n=${par%%:*}; fx=${par#*:}
  ogg -i "$F/vapor.mp3" -i "$F/vapor.mp3" -filter_complex \
    "[0]$fx,atrim=start=4,asetpts=PTS-STARTPTS[a];[1]$fx,atrim=0:4,asetpts=PTS-STARTPTS[b];[a][b]acrossfade=d=4:c1=tri:c2=tri,loudnorm=I=-26" $A/$n.ogg
done
