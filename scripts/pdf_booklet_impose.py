"""
Impose A5 portrait pages onto A4 landscape sheets for booklet printing.

Pages are arranged in printer's signature order so that after duplex printing,
folding and saddle-stitching (stapling in the middle), pages read in sequence.

Layout per sheet:
  Front side: [last-N, first+N]  (outer wrap)
  Back  side: [first+N+1, last-N-1]  (inner content)

Blank pages are inserted automatically to pad the total to a multiple of 4.

Requires: pymupdf (pip install pymupdf)

Usage:
    python3 pdf_booklet_impose.py <input.pdf> <output.pdf>

    Output has 2 × ceil(n/4) pages interleaved as:
      sheet 1 front, sheet 1 back, sheet 2 front, sheet 2 back, ...

    Print with duplex "flip on short edge" (landscape sheets).

Example:
    python3 pdf_booklet_impose.py moc/pdf/moc-66844-grid-6up.pdf moc/pdf/moc-66844-booklet-a4.pdf
"""

import sys
import math
import argparse
import fitz  # pymupdf

A4_W = 841.9
A4_H = 595.3
A5_W = A4_W / 2   # 420.95
A5_H = A4_H       # 595.3


def booklet_order(n):
    """
    Return list of (front_left, front_right, back_left, back_right) tuples
    for each sheet, 1-indexed. 0 = blank page.
    n must be a multiple of 4.
    """
    sheets = []
    lo, hi = 1, n
    while lo < hi:
        sheets.append((hi, lo, lo + 1, hi - 1))
        lo += 2
        hi -= 2
    return sheets


def place_page(out_page, src, page_idx, rect):
    """Draw source page (0-indexed) into rect on out_page. None or out-of-range = blank."""
    if page_idx is None or page_idx < 1 or page_idx > len(src):
        return  # leave blank
    out_page.show_pdf_page(rect, src, page_idx - 1)


def main():
    parser = argparse.ArgumentParser(description="Booklet imposition: A5 pages → A4 duplex sheets.")
    parser.add_argument("input",  help="Source PDF (A5 portrait pages)")
    parser.add_argument("output", help="Output PDF (A4 landscape, duplex-ready)")
    args = parser.parse_args()

    src = fitz.open(args.input)
    n_src = len(src)

    # Pad to multiple of 4
    n = math.ceil(n_src / 4) * 4
    print(f"Source pages: {n_src}, padded to: {n} ({(n - n_src)} blank)")

    sheets = booklet_order(n)

    left_rect  = fitz.Rect(0,       0, A5_W, A5_H)
    right_rect = fitz.Rect(A5_W,    0, A4_W, A5_H)

    out = fitz.open()

    for sheet_num, (fl, fr, bl, br) in enumerate(sheets, 1):
        # Front side
        front = out.new_page(width=A4_W, height=A4_H)
        place_page(front, src, fl, left_rect)
        place_page(front, src, fr, right_rect)

        # Back side
        back = out.new_page(width=A4_W, height=A4_H)
        place_page(back, src, bl, left_rect)
        place_page(back, src, br, right_rect)

        print(f"  Sheet {sheet_num}: front [{fl or 'blank'},{fr or 'blank'}]  back [{bl or 'blank'},{br or 'blank'}]")

    out.save(args.output, garbage=4, deflate=True)
    print(f"\nSaved {len(out)} pages ({len(sheets)} sheets) → {args.output}")
    print("Print duplex, flip on SHORT edge. Fold and saddle-stitch.")


if __name__ == "__main__":
    main()
