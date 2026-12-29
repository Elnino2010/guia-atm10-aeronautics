#!/usr/bin/env bash
# Regenera la guia. Uso: ATM_INSTANCE=<carpeta de la instancia> TR=<zip de traductor-es-traducciones> PY=<python con pillow, numpy y markdown-it-py> bash generar.sh <carpeta de salida>
set -e
cd "$(dirname "$0")"; G="$PWD"; T="$G/tmp"; O="$1"; mkdir -p "$T" "$O"; export ATM_CACHE="$T"; PY="${PY:-python} -X utf8"
$PY objetos.py "$G" "$T/items.json"
$PY raw.py "$T/raw.json" "$T/items.json" "$T/lang.json"
node kjs.mjs "$T/raw.json" "$T/recipes.json"
$PY quests.py "$T" "$O" "$TR" & a=$!; $PY books.py "$T" "$O" "$TR" & b=$!; wait $a; wait $b
$PY union.py "$T"
$PY icons.py "$T/allitems.json" "$T/icons.pkl"
$PY build.py "$T" "$O" "$TR"
