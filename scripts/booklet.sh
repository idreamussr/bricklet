#!/usr/bin/env bash
# Impose a PDF into booklet/signature order for duplex A4 printing.
# Wraps pdf_booklet_impose.py with simple path defaults.
#
# Usage:
#   ./booklet.sh <input.pdf> [output.pdf]
#
#   output.pdf defaults to <input_dir>/<basename>-booklet.pdf
#
# Example:
#   ./scripts/booklet.sh moc/pdf/moc-66844-grid-6up.pdf
#   ./scripts/booklet.sh moc/pdf/moc-66844-grid-6up.pdf moc/pdf/moc-66844-booklet-a4.pdf

set -euo pipefail

SCRIPTS_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV="$SCRIPTS_DIR/../.venv"

if [ $# -lt 1 ]; then
    echo "Usage: $0 <input.pdf> [output.pdf]" >&2
    exit 1
fi

INPUT="$1"
INPUT_DIR="$(dirname "$INPUT")"
BASENAME="$(basename "$INPUT" .pdf)"

if [ $# -ge 2 ]; then
    OUTPUT="$2"
else
    OUTPUT="$INPUT_DIR/${BASENAME}-booklet.pdf"
fi

source "$VENV/bin/activate"

python3 "$SCRIPTS_DIR/pdf_booklet_impose.py" "$INPUT" "$OUTPUT"
