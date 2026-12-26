"""
Combine single-image PDF pages into a grid layout on A5 pages.
Each source page contains one image; this script places N images per output page
in row-major order, scaled to fit within each cell with margins.

Content is clipped to the actual image bounds on each source page (strips page
margins), then scaled by --scale factor before fitting into the cell.

Requires: pymupdf (pip install pymupdf)

Usage:
    python3 pdf_combine_pages_grid.py <input.pdf> <output.pdf> [--per-page 4|6] [--cols 2] [--scale 1.0]

    --per-page  images per output page (default: 6)
    --cols      columns in grid (default: 2); rows = ceil(per_page / cols)
    --scale     scale content relative to cell before fitting, e.g. 1.2 = 120% (default: 1.2)

Output page size is A5 (148 x 210 mm = 419.5 x 595.3 pts), portrait.

Example:
    python3 pdf_combine_pages_grid.py moc/pdf/moc-66844-instructions.pdf moc/pdf/moc-66844-grid-6up.pdf --per-page 6 --cols 2 --scale 1.2
"""

import sys
import math
import argparse
import fitz  # pymupdf


# A5 portrait in points (1 pt = 1/72 inch)
A5_W = 419.5
A5_H = 595.3

PAGE_MARGIN = 14   # outer margin pts
CELL_PAD    = 4    # padding inside each cell


def fit_rect(src_w, src_h, dst_rect, scale=1.0):
    """
    Return a Rect that fits src proportionally centered inside dst_rect,
    with content scaled by `scale` (values > 1 zoom in, may clip edges slightly).
    """
    dw = dst_rect.width  - 2 * CELL_PAD
    dh = dst_rect.height - 2 * CELL_PAD
    base_scale = min(dw / src_w, dh / src_h)
    final_scale = base_scale * scale
    fw = src_w * final_scale
    fh = src_h * final_scale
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


def image_clip_rect(src_page):
    """
    Return the tight bounding rect of the first image on the page.
    Falls back to full page rect if no image found.
    """
    images = src_page.get_images(full=True)
    if images:
        rects = src_page.get_image_rects(images[0][0])
        if rects:
            return rects[0]
    return src_page.rect


def main():
    parser = argparse.ArgumentParser(description="Combine single-image PDF pages into an A5 grid.")
    parser.add_argument("input",     help="Source PDF")
    parser.add_argument("output",    help="Output PDF")
    parser.add_argument("--per-page", type=int,   default=6,   help="Images per output page (default 6)")
    parser.add_argument("--cols",     type=int,   default=2,   help="Grid columns (default 2)")
    parser.add_argument("--scale",    type=float, default=1.2, help="Content scale factor (default 1.2 = 120%%)")
    args = parser.parse_args()

    per_page = args.per_page
    cols     = args.cols
    rows     = math.ceil(per_page / cols)
    scale    = args.scale

    src = fitz.open(args.input)
    out = fitz.open()

    out_page = None
    slot = 0
    out_page_num = 0

    for page_num, src_page in enumerate(src):
        if slot == 0:
            out_page = out.new_page(width=A5_W, height=A5_H)
            out_page_num += 1

        col = slot % cols
        row = slot // cols

        clip  = image_clip_rect(src_page)
        cell  = cell_rect(col, row, cols, rows)
        dest  = fit_rect(clip.width, clip.height, cell, scale=scale)

        out_page.show_pdf_page(dest, src, page_num, clip=clip)

        # Step number label
        out_page.insert_text(
            (cell.x0 + CELL_PAD, cell.y1 - CELL_PAD),
            str(page_num + 1),
            fontsize=6,
            color=(0.5, 0.5, 0.5),
        )

        slot += 1
        if slot >= per_page:
            # Page number at bottom center before moving to next output page
            out_page.insert_textbox(
                fitz.Rect(0, A5_H - 16, A5_W, A5_H - 2),
                str(out_page_num),
                fontsize=9,
                fontname="Helvetica-Bold",
                color=(0.2, 0.2, 0.2),
                align=1,  # center
            )
            slot = 0

    # Page number for the last (possibly partial) output page
    if slot > 0:
        out_page.insert_textbox(
            fitz.Rect(0, A5_H - 16, A5_W, A5_H - 2),
            str(out_page_num),
            fontsize=9,
            fontname="Helvetica-Bold",
            color=(0.2, 0.2, 0.2),
            align=1,  # center
        )

    out.save(args.output, garbage=4, deflate=True)
    print(f"Saved {len(out)} page(s) → {args.output}")


if __name__ == "__main__":
    main()
