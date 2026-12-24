#!/bin/bash
# Alle Einstellungen einer Folge parallel rendern (fertige Bilder werden uebersprungen, Abbruch und Neustart sind also moeglich).
#   studio/rendern.sh <folge> <ordner> "<einstellungen>"      Umgebung: SPP=6 RES=720 (Endqualitaet), SPP=2 RES=270 (Vorschau), KERNE=4, PY=python3
cd "$(dirname "$0")/.."; export FOLGE=$1 Z=$2 SPP=${SPP:-6} RES=${RES:-720} THR=1 PY=${PY:-python3}; mkdir -p "$Z/log"
(for n in $3; do echo "$n 0/24"; done                        # zuerst jedes 24. Bild als Stichprobe
 for n in $3; do echo "$n 0/2"; echo "$n 1/2"; done) | xargs -P"${KERNE:-4}" -L1 bash -c '
  case $0 in split*) d=$Z/$0;; *) d=$Z/main;; esac; mkdir -p "$d"; l=$Z/log/$0.${1//\//_}.log
  PART=$1 $PY studio/render.py $0 anim "$d" 30 > "$l" 2>&1; grep -h "^DONE" "$l" || echo "FEHLER $0 $1, siehe $l"'
