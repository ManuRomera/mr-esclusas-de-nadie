#!/bin/bash
# Sonidos del Tambor, sintetizados con ffmpeg (propios, sin licencia ajena). Uso: tools/sonidos-tambor.sh
# trinquete: el aviso antes del pulso. golpe-{tono}-{altura}: el giro de una planta oído desde debajo, encima o dentro
# (alrededor lleva además el arrastre de la sala que se desliza). siseo: la pared caliente de la sala quieta.
set -euo pipefail
cd "$(dirname "$0")/../assets/sonido/tambor"
ogg() { ffmpeg -loglevel error -y "$@" -ar 48000 -ac 1 -c:a libopus -b:a 96k; }
# Trinquete: ocho dientes que se aceleran, y dos «clac» graves que traban las escotillas.
ogg -filter_complex "\
aevalsrc='0.8*sin(2*PI*1900*t)*exp(-90*mod(t,0.24-0.02*floor(t/0.24)))*lt(t,1.9)+0.6*sin(2*PI*1300*t)*exp(-120*mod(t,0.24))*lt(t,1.9)':s=48000:d=1.9[d];\
aevalsrc='0.9*sin(2*PI*95*t)*exp(-14*t)+0.5*sin(2*PI*640*t)*exp(-30*t)':s=48000:d=0.7,asplit[c1][c2];[c2]adelay=450[c2b];[c1][c2b]amix=normalize=0[clac];\
[d][clac]concat=n=2:v=0:a=1,highpass=f=80,alimiter=limit=0.9:level=disabled" trinquete.ogg
for par in grave:65 medio:120 agudo:220; do tono=${par%%:*}; f=${par##*:}
  base="0.9*sin(2*PI*$f*t)*exp(-2.2*t)+0.45*sin(2*PI*$f*2.76*t)*exp(-4*t)+0.25*sin(2*PI*$f*5.4*t)*exp(-7*t)"
  ogg -f lavfi -i "aevalsrc='$base':s=48000:d=3.5" -af "lowpass=f=500,volume=0.8,alimiter=limit=0.9:level=disabled" golpe-$tono-debajo.ogg
  ogg -f lavfi -i "aevalsrc='$base':s=48000:d=3.5" -af "lowpass=f=700,aecho=0.8:0.7:70|160:0.4|0.25,volume=0.7,alimiter=limit=0.9:level=disabled" golpe-$tono-encima.ogg
  ogg -f lavfi -i "aevalsrc='$base':s=48000:d=3.5" -f lavfi -i "anoisesrc=color=brown:amplitude=0.5:s=48000:d=3.5" -filter_complex \
    "[1]bandpass=f=220:w=300,afade=t=in:st=0.3:d=0.4,afade=t=out:st=1.6:d=1.4,volume=0.7[arrastre];[0][arrastre]amix=normalize=0,alimiter=limit=0.9:level=disabled" golpe-$tono-alrededor.ogg
done
ogg -f lavfi -i "anoisesrc=color=white:amplitude=0.25:s=48000:d=4" -af "highpass=f=3000,afade=t=in:d=1,afade=t=out:st=2.8:d=1.2,tremolo=f=3:d=0.3" siseo.ogg
