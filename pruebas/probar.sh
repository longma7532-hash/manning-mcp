#!/usr/bin/env bash
# Compila el servidor y compara sus respuestas con las esperadas.
set -euo pipefail
cd "$(dirname "$0")/.."

bazel build //servidor
./bazel-bin/servidor/servidor < pruebas/sesion.jsonl > /tmp/respuestas.jsonl

if diff -u pruebas/respuestas_esperadas.jsonl /tmp/respuestas.jsonl; then
    echo "OK: las $(grep -c . pruebas/respuestas_esperadas.jsonl) respuestas coinciden."
else
    echo "Las respuestas cambiaron (ver diff arriba)." >&2
    exit 1
fi
