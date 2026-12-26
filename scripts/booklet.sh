#!/usr/bin/env bash
# Impose a PDF into booklet/signature order for duplex A4 printing.
# Optionally prepends a front cover and appends a back cover from a source PDF,
# with correct blank padding so covers land on the outer faces of sheet 1.
#
# Usage:
#   ./booklet.sh <input.pdf> [output.pdf] [--covers <source.pdf> <front_page> <back_page>]
#
#   output.pdf defaults to <input_dir>/<basename>-booklet.pdf
#
# Example:
#   ./scripts/booklet.sh moc/pdf/moc-66844-grid-6up.pdf
#   ./scripts/booklet.sh moc/pdf/moc-66844-grid-6up.pdf moc/pdf/moc-66844-booklet-a4.pdf
#   ./scripts/booklet.sh moc/pdf/moc-66844-grid-6up.pdf moc/pdf/moc-66844-booklet-a4.pdf --covers moc/pdf/moc-66844-raw.pdf 1 53

set -euo pipefail

SCRIPTS_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV="$SCRIPTS_DIR/../.venv"

if [ $# -lt 1 ]; then
    echo "Usage: $0 <input.pdf> [output.pdf] [--covers <source.pdf> <front_page> <back_page>]" >&2
    exit 1
fi

INPUT="$1"
INPUT_DIR="$(dirname "$INPUT")"
BASENAME="$(basename "$INPUT" .pdf)"

# Second arg is output if it doesn't start with --
if [ $# -ge 2 ] && [[ "$2" != --* ]]; then
    OUTPUT="$2"
    shift 2
else
    OUTPUT="$INPUT_DIR/${BASENAME}-booklet.pdf"
    shift 1
fi

COVERS_SOURCE=""
COVERS_FRONT=""
COVERS_BACK=""

while [ $# -gt 0 ]; do
    case "$1" in
        --covers)
            COVERS_SOURCE="$2"
            COVERS_FRONT="$3"
            COVERS_BACK="$4"
            shift 4
            ;;
        *)
            echo "Unknown argument: $1" >&2
            exit 1
            ;;
    esac
done

source "$VENV/bin/activate"

IMPOSE_INPUT="$INPUT"

if [ -n "$COVERS_SOURCE" ]; then
    WITH_COVERS_PDF="${INPUT_DIR}/${BASENAME}-with-covers.pdf"
    echo "Adding covers from $COVERS_SOURCE (front=$COVERS_FRONT, back=$COVERS_BACK)..."
    python3 "$SCRIPTS_DIR/pdf_add_covers.py" "$INPUT" "$COVERS_SOURCE" "$COVERS_FRONT" "$COVERS_BACK" "$WITH_COVERS_PDF"
    IMPOSE_INPUT="$WITH_COVERS_PDF"
fi

python3 "$SCRIPTS_DIR/pdf_booklet_impose.py" "$IMPOSE_INPUT" "$OUTPUT"
