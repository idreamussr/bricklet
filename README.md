# MOC PDF Booklet Toolkit

A pipeline for turning a Safari `.webarchive` snapshot of an online MOC instructions viewer into a print-ready A4 booklet — ready to fold and saddle-stitch.

---

## What it produces

| Output | Description |
|--------|-------------|
| `*-instructions.pdf` | Instruction pages only, stripped of cover and back |
| `*-grid-6up.pdf` | 6 steps per A5 page, 2×3 grid at 120% scale, with page numbers |
| `*-print-a4.pdf` | Two A5 pages side by side on A4 landscape, for flat printing |
| `*-booklet-a4.pdf` | Signature-imposed A4 duplex sheets — print, fold, staple |

---

## Quick start

```bash
# Set up environment
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

### From a `.webarchive` (full pipeline)

```bash
# Flat print (5 sheets)
./scripts/build_print_pdf.sh moc/moc-66844.webarchive 2 52 moc/pdf

# Booklet (3 sheets, fold + staple)
./scripts/build_print_pdf.sh moc/moc-66844.webarchive 2 52 moc/pdf --booklet

# Booklet with front and back covers
./scripts/build_print_pdf.sh moc/moc-66844.webarchive 2 52 moc/pdf --booklet --with-covers
```

### From an already-downloaded PDF

```bash
./scripts/booklet.sh moc/pdf/moc-66844.pdf
```

Output: `moc/pdf/moc-66844-booklet-a4.pdf`

Page range and covers are preconfigured inside `booklet.sh` — no other arguments needed.

---

## Pipeline steps

```
.webarchive
    │
    ├─ [1] webarchive_download_pdf.sh   extract PDF URL → download raw PDF
    │
    ├─ [2] pdf_extract_pages.py         strip covers, keep instruction pages
    │
    ├─ [3] pdf_combine_pages_grid.py    6 steps per A5 page, 2×3 grid, 120% scale
    │
    ├─ [3.5] pdf_add_covers.py          prepend front cover, append back cover
    │         (--with-covers only)      blank-padded so total is multiple of 4
    │
    └─ [4a] pdf_a5_pair_to_a4.py        flat print: 2× A5 side by side on A4
        [4b] pdf_booklet_impose.py      booklet: signature order for duplex/fold/stitch
```

### Booklet sheet layout (9 content pages + covers = 12 pages, 3 sheets)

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
| [`webarchive_download_pdf.sh`](scripts/webarchive_download_pdf.sh) | Extract PDF URL from `.webarchive` and download |
| [`webarchive_extract_url.py`](scripts/webarchive_extract_url.py) | Decode main URL and query params from a `.webarchive` |
| [`webarchive_summarize.py`](scripts/webarchive_summarize.py) | Print structure of a `.webarchive` binary plist |
| [`pdf_extract_pages.py`](scripts/pdf_extract_pages.py) | Extract a page range from a PDF |
| [`pdf_combine_pages_grid.py`](scripts/pdf_combine_pages_grid.py) | Combine single-image pages into an A5 grid |
| [`pdf_add_covers.py`](scripts/pdf_add_covers.py) | Prepend/append cover pages with booklet-correct padding |
| [`pdf_booklet_impose.py`](scripts/pdf_booklet_impose.py) | Impose pages in signature order for duplex printing |
| [`pdf_a5_pair_to_a4.py`](scripts/pdf_a5_pair_to_a4.py) | Pair A5 pages side by side on A4 landscape sheets |
| [`pdf_count_pages.py`](scripts/pdf_count_pages.py) | Count pages in a PDF (no dependencies) |

See [`scripts/INDEX.md`](scripts/INDEX.md) for full usage of each script.

---

## Requirements

- Python 3.9+
- [`pymupdf`](https://pymupdf.readthedocs.io/) — PDF rendering and manipulation
- [`pypdf`](https://pypdf.readthedocs.io/) — PDF page extraction

```bash
pip install -r requirements.txt
```
