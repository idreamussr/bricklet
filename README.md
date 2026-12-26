# MOC Instructions — PDF Processing Pipeline

Steps to go from a Safari `.webarchive` snapshot to a print-ready A4 PDF.

1. **Identify the webarchive** — an Apple binary plist containing a Safari snapshot of an online PDF viewer
2. **Extract the PDF URL** from the webarchive's main resource query parameters (`webarchive_extract_url.py`)
3. **Download the PDF** directly from the extracted URL (`webarchive_download_pdf.sh`)
4. **Extract the instruction page range** — strip cover and back pages, keep only assembly steps (`pdf_extract_pages.py`)
5. **Combine into a grid** — 6 steps per A5 page in a 2×3 layout (`pdf_combine_pages_grid.py --per-page 6 --cols 2`)
6. **Pair for printing** — place two A5 portrait pages side by side on A4 landscape sheets (`pdf_a5_pair_to_a4.py`)

## Scripts

See `scripts/INDEX.md` for the full list of scripts with usage.

## Requirements

```
pip install -r requirements.txt
```
