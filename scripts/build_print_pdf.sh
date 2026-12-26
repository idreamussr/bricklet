#!/usr/bin/env bash
# Full pipeline: .webarchive -> print-ready A4 PDF.
#
# Steps:
#   1. Extract PDF URL from webarchive and download
#   2. Extract instruction page range (strip cover/back)
#   3. Combine into 6-up A5 grid at 120% scale
#   3.5 (--with-covers) Prepend front cover and append back cover as full A5 pages
#   4a. (default)   Pair A5 pages side by side on A4 landscape sheets
#   4b. (--booklet) Impose pages in signature order for duplex/fold/saddle-stitch
#
# Usage:
#   ./build_print_pdf.sh <file.webarchive> <start_page> <end_page> <output_dir> [--booklet] [--with-covers]
#
#   --with-covers  takes page 1 and the last page of the raw PDF as front/back covers
#
# Example:
#   ./scripts/build_print_pdf.sh moc/moc-66844.webarchive 2 52 moc/pdf
#   ./scripts/build_print_pdf.sh moc/moc-66844.webarchive 2 52 moc/pdf --booklet
#   ./scripts/build_print_pdf.sh moc/moc-66844.webarchive 2 52 moc/pdf --booklet --with-covers

set -euo pipefail

SCRIPTS_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV="$SCRIPTS_DIR/../.venv"

if [ $# -lt 4 ]; then
    echo "Usage: $0 <file.webarchive> <start_page> <end_page> <output_dir> [--booklet] [--with-covers]" >&2
    exit 1
fi

WEBARCHIVE="$1"
START="$2"
END="$3"
OUT_DIR="$4"
shift 4

MODE=""
WITH_COVERS=0
for arg in "$@"; do
    case "$arg" in
        --booklet)      MODE="booklet" ;;
        --with-covers)  WITH_COVERS=1 ;;
    esac
done

source "$VENV/bin/activate"

mkdir -p "$OUT_DIR"

BASENAME=$(basename "$WEBARCHIVE" .webarchive)
RAW_PDF="$OUT_DIR/${BASENAME}-raw.pdf"
INSTRUCTIONS_PDF="$OUT_DIR/${BASENAME}-instructions.pdf"
GRID_PDF="$OUT_DIR/${BASENAME}-grid-6up.pdf"
GRID_WITH_COVERS_PDF="$OUT_DIR/${BASENAME}-grid-6up-covers.pdf"

echo "==> [1/4] Downloading PDF from webarchive..."
bash "$SCRIPTS_DIR/webarchive_download_pdf.sh" "$WEBARCHIVE" "$RAW_PDF"

echo "==> [2/4] Extracting pages $START to $END..."
python3 "$SCRIPTS_DIR/pdf_extract_pages.py" "$RAW_PDF" "$INSTRUCTIONS_PDF" "$START" "$END"

echo "==> [3/4] Building 6-up A5 grid at 120% scale..."
python3 "$SCRIPTS_DIR/pdf_combine_pages_grid.py" "$INSTRUCTIONS_PDF" "$GRID_PDF" --per-page 6 --cols 2 --scale 1.2

IMPOSE_INPUT="$GRID_PDF"

if [ "$WITH_COVERS" = "1" ]; then
    echo "==> [3.5/4] Adding front and back covers..."
    TOTAL_PAGES=$(python3 -c "import fitz; print(len(fitz.open('$RAW_PDF')))")
    python3 "$SCRIPTS_DIR/pdf_add_covers.py" "$GRID_PDF" "$RAW_PDF" 1 "$TOTAL_PAGES" "$GRID_WITH_COVERS_PDF"
    IMPOSE_INPUT="$GRID_WITH_COVERS_PDF"
fi

if [ "$MODE" = "booklet" ]; then
    PRINT_PDF="$OUT_DIR/${BASENAME}-booklet-a4.pdf"
    echo "==> [4/4] Imposing pages in booklet/signature order..."
    python3 "$SCRIPTS_DIR/pdf_booklet_impose.py" "$IMPOSE_INPUT" "$PRINT_PDF"
else
    PRINT_PDF="$OUT_DIR/${BASENAME}-print-a4.pdf"
    echo "==> [4/4] Pairing A5 pages onto A4 sheets..."
    python3 "$SCRIPTS_DIR/pdf_a5_pair_to_a4.py" "$IMPOSE_INPUT" "$PRINT_PDF"
fi

echo ""
echo "Done: $PRINT_PDF"
