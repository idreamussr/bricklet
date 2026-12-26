"""
Combine single-image PDF pages into a grid layout on A5 pages.
Each source page contains one image; this script places N images per output page
in row-major order, scaled to fit within each cell with margins.

Requires: pymupdf (pip install pymupdf)

Usage:
    python3 pdf_combine_pages_grid.py <input.pdf> <output.pdf> [--per-page 4|6] [--cols 2]

    --per-page  images per output page (default: 4)
    --cols      columns in grid (default: 2); rows = ceil(per_page / cols)

Output page size is A5 (148 x 210 mm = 419.5 x 595.3 pts), portrait.

Example:
    python3 pdf_combine_pages_grid.py moc/pdf/moc-66844-instructions.pdf moc/pdf/moc-66844-grid.pdf --per-page 4 --cols 2
"""

import sys
import math
import argparse
import fitz  # pymupdf


# A5 portrait in points (1 pt = 1/72 inch)
A5_W = 419.5
A5_H = 595.3

PAGE_MARGIN = 14   # outer margin pts
CELL_PAD    = 6    # padding inside each cell


def fit_rect(src_w, src_h, dst_rect):
    """Return a Rect that fits src proportionally centered inside dst_rect."""
    dw = dst_rect.width  - 2 * CELL_PAD
    dh = dst_rect.height - 2 * CELL_PAD
    scale = min(dw / src_w, dh / src_h)
    fw, fh = src_w * scale, src_h * scale
    x0 = dst_rect.x0 + CELL_PAD + (dw - fw) / 2
    y0 = dst_rect.y0 + CELL_PAD + (dh - fh) / 2
    return fitz.Rect(x0, y0, x0 + fw, y0 + fh)


def cell_rect(col, row, cols, rows):
    """Return the bounding Rect for cell (col, row) on an A5 page."""
    cw = (A5_W - 2 * PAGE_MARGIN) / cols
    ch = (A5_H - 2 * PAGE_MARGIN) / rows
    x0 = PAGE_MARGIN + col * cw
    y0 = PAGE_MARGIN + row * ch
    return fitz.Rect(x0, y0, x0 + cw, y0 + ch)


def main():
    parser = argparse.ArgumentParser(description="Combine single-image PDF pages into an A5 grid.")
    parser.add_argument("input",  help="Source PDF")
    parser.add_argument("output", help="Output PDF")
    parser.add_argument("--per-page", type=int, default=4, help="Images per output page (default 4)")
    parser.add_argument("--cols",     type=int, default=2, help="Grid columns (default 2)")
    args = parser.parse_args()

    per_page = args.per_page
    cols     = args.cols
    rows     = math.ceil(per_page / cols)

    src = fitz.open(args.input)
    out = fitz.open()

    out_page = None
    slot = 0

    for page_num, src_page in enumerate(src):
        if slot == 0:
            out_page = out.new_page(width=A5_W, height=A5_H)

        col = slot % cols
        row = slot // cols

        # Get the image on this source page
        images = src_page.get_images(full=True)
        if not images:
            slot += 1
            if slot >= per_page:
                slot = 0
            continue

        xref = images[0][0]
        img_info = src.extract_image(xref)
        img_w = img_info["width"]
        img_h = img_info["height"]

        cell = cell_rect(col, row, cols, rows)
        dest = fit_rect(img_w, img_h, cell)

        # Draw image into output page
        out_page.show_pdf_page(dest, src, page_num, clip=src_page.rect)

        # Draw step number
        label = str(page_num + 1)
        out_page.insert_text(
            (cell.x0 + CELL_PAD, cell.y1 - CELL_PAD),
            label,
            fontsize=6,
            color=(0.5, 0.5, 0.5),
        )

        slot += 1
        if slot >= per_page:
            slot = 0

    out.save(args.output, garbage=4, deflate=True)
    print(f"Saved {len(out)} page(s) → {args.output}")


if __name__ == "__main__":
    main()
