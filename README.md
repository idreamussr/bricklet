# bricklet

Convert LEGO MOC instruction PDFs into print-ready A4 booklets. Each oversized instruction page gets combined into a compact grid, then imposed for duplex printing — fold and saddle-stitch into a booklet you can hold while building.

Also supports Safari `.webarchive` files from online MOC viewers as a source.

---

## Quick start

```bash
git clone https://github.com/idreamussr/bricklet.git
cd bricklet
./scripts/booklet.sh instructions.pdf
```

The script creates the Python environment and installs dependencies automatically on first run.

Output: `instructions-booklet-a4.pdf` — ready to print, fold, and staple.

## Example

| Before | After |
|--------|-------|
| ![54 single-step pages](docs/images/before-one-step-54-pages.png) | ![6-up grid, duplex sheets](docs/images/after-6-doubleside-pages.png) |

---

## What it produces

| Output | Description |
|--------|-------------|
| `*-instructions.pdf` | Instruction pages only, stripped of cover and back |
| `*-grid-6up.pdf` | 6 steps per A5 page, 2×3 grid at 120% scale, with page numbers |
| `*-print-a4.pdf` | Two A5 pages side by side on A4 landscape, for flat printing |
| `*-booklet-a4.pdf` | Signature-imposed A4 duplex sheets — print, fold, staple |

---

## Usage

### From a PDF (main use case)

```bash
./scripts/booklet.sh instructions.pdf
```

Page range and covers are auto-detected. Output lands next to the input file.

### From a Safari `.webarchive`

```bash
# Flat print
./scripts/build_print_pdf.sh file.webarchive 2 52 output/

# Booklet
./scripts/build_print_pdf.sh file.webarchive 2 52 output/ --booklet

# Booklet with covers
./scripts/build_print_pdf.sh file.webarchive 2 52 output/ --booklet --with-covers
```

---

## Pipeline

```
raw PDF
    │
    ├─ [1] pdf_extract_pages.py         strip covers, keep instruction pages
    │
    ├─ [2] pdf_combine_pages_grid.py    6 steps per A5 page, 2×3 grid, 120% scale
    │
    ├─ [2.5] pdf_add_covers.py          prepend front cover, append back cover
    │                                   blank-padded so total is multiple of 4
    │
    └─ [3a] pdf_a5_pair_to_a4.py        flat print: 2× A5 side by side on A4
        [3b] pdf_booklet_impose.py      booklet: signature order for duplex/fold/stitch
```

### Booklet sheet layout

| Sheet | Front (left → right) | Back (left → right) |
|-------|----------------------|---------------------|
| 1 | back cover, front cover | p2, blank |
| 2 | p10, p3 | p4, p9 |
| 3 | p8, p5 | p6, p7 |

Print duplex, **flip on short edge**. Stack sheets, fold, staple in the middle.

---

## Scripts

| Script | Purpose |
|--------|---------|
| [`booklet.sh`](scripts/booklet.sh) | **Main entry point** — full pipeline from raw PDF to booklet |
| [`build_print_pdf.sh`](scripts/build_print_pdf.sh) | Full pipeline from `.webarchive` with flat or booklet output |
| [`pdf_extract_pages.py`](scripts/pdf_extract_pages.py) | Extract a page range from a PDF |
| [`pdf_combine_pages_grid.py`](scripts/pdf_combine_pages_grid.py) | Combine single-image pages into an A5 grid |
| [`pdf_add_covers.py`](scripts/pdf_add_covers.py) | Prepend/append cover pages with booklet-correct padding |
| [`pdf_booklet_impose.py`](scripts/pdf_booklet_impose.py) | Impose pages in signature order for duplex printing |
| [`pdf_a5_pair_to_a4.py`](scripts/pdf_a5_pair_to_a4.py) | Pair A5 pages side by side on A4 landscape sheets |
| [`pdf_count_pages.py`](scripts/pdf_count_pages.py) | Count pages in a PDF (no dependencies) |
| [`webarchive_download_pdf.sh`](scripts/webarchive_download_pdf.sh) | Extract PDF URL from `.webarchive` and download |
| [`webarchive_extract_url.py`](scripts/webarchive_extract_url.py) | Decode main URL and query params from a `.webarchive` |
| [`webarchive_summarize.py`](scripts/webarchive_summarize.py) | Print structure of a `.webarchive` binary plist |

See [`scripts/INDEX.md`](scripts/INDEX.md) for full usage of each script.

---

## Requirements

- Python 3.9+
- [`pymupdf`](https://pymupdf.readthedocs.io/) — PDF rendering and manipulation
- [`pypdf`](https://pypdf.readthedocs.io/) — PDF page extraction

Dependencies are installed automatically when you first run `booklet.sh`. To install manually:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```
