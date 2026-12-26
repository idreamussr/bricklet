#!/usr/bin/env bash
# Create a print-ready booklet from a MOC raw PDF.
# Hardcoded config: instruction pages 2-52, covers on pages 1 and last.
#
# Usage:
#   ./booklet.sh <raw.pdf> [output.pdf]
#
#   output.pdf defaults to <input_dir>/<basename>-booklet-a4.pdf
#
# Example:
#   ./scripts/booklet.sh moc/pdf/moc-66844-raw.pdf
#   ./scripts/booklet.sh moc/pdf/moc-66844-raw.pdf moc/pdf/moc-66844-booklet-a4.pdf

set -euo pipefail

SCRIPTS_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV="$SCRIPTS_DIR/../.venv"

# --- Setup: create venv and install dependencies if needed ---
if [ ! -d "$VENV" ]; then
    echo "==> Setting up Python environment..."
    python3 -m venv "$VENV"
    source "$VENV/bin/activate"
    pip install -q -r "$SCRIPTS_DIR/../requirements.txt"
    echo "==> Environment ready."
else
    source "$VENV/bin/activate"
fi
# -------------------------------------------------------------

# --- Configuration ---
INSTRUCTION_START=2
# INSTRUCTION_END: last instruction page; auto-detected as (total pages - 1) to skip back cover
# COVER_FRONT: first page of raw PDF
COVER_FRONT=1
# COVER_BACK: auto-detected as last page of raw PDF
# ---------------------

if [ $# -lt 1 ]; then
    echo "Usage: $0 <raw.pdf> [output.pdf]" >&2
    exit 1
fi

RAW_PDF="$1"
INPUT_DIR="$(dirname "$RAW_PDF")"
BASENAME="$(basename "$RAW_PDF" .pdf)"

if [ $# -ge 2 ]; then
    OUTPUT="$2"
else
    OUTPUT="$INPUT_DIR/${BASENAME}-booklet-a4.pdf"
fi

# Auto-detect last page as back cover and second-to-last as instruction end
ABS_RAW_PDF="$(cd "$(dirname "$RAW_PDF")" && pwd)/$(basename "$RAW_PDF")"
COVER_BACK=$(python3 -c "import fitz; print(len(fitz.open('$ABS_RAW_PDF')))")
INSTRUCTION_END=$((COVER_BACK - 1))

INSTRUCTIONS_PDF="$INPUT_DIR/${BASENAME}-instructions.pdf"
GRID_PDF="$INPUT_DIR/${BASENAME}-grid-6up.pdf"
GRID_WITH_COVERS_PDF="$INPUT_DIR/${BASENAME}-grid-6up-covers.pdf"

echo "==> [1/3] Extracting pages $INSTRUCTION_START to $INSTRUCTION_END..."
python3 "$SCRIPTS_DIR/pdf_extract_pages.py" "$RAW_PDF" "$INSTRUCTIONS_PDF" "$INSTRUCTION_START" "$INSTRUCTION_END"

echo "==> [2/3] Building 6-up A5 grid at 120% scale..."
python3 "$SCRIPTS_DIR/pdf_combine_pages_grid.py" "$INSTRUCTIONS_PDF" "$GRID_PDF" --per-page 6 --cols 2 --scale 1.2

echo "==> [2.5/3] Adding covers (front=$COVER_FRONT, back=$COVER_BACK)..."
python3 "$SCRIPTS_DIR/pdf_add_covers.py" "$GRID_PDF" "$RAW_PDF" "$COVER_FRONT" "$COVER_BACK" "$GRID_WITH_COVERS_PDF"

echo "==> [3/3] Imposing booklet..."
python3 "$SCRIPTS_DIR/pdf_booklet_impose.py" "$GRID_WITH_COVERS_PDF" "$OUTPUT"

echo "==> Cleaning up intermediate files..."
rm -f "$INSTRUCTIONS_PDF" "$GRID_PDF" "$GRID_WITH_COVERS_PDF"

echo ""
echo "Done: $OUTPUT"
