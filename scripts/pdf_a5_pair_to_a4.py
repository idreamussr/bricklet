"""
Place pairs of A5 portrait pages side by side on A4 landscape sheets.
Odd-numbered last page gets its own sheet with the right half blank.

Requires: pymupdf (pip install pymupdf)

Usage:
    python3 pdf_a5_pair_to_a4.py <input.pdf> <output.pdf>

Example:
    python3 pdf_a5_pair_to_a4.py moc/pdf/moc-66844-grid-6up.pdf moc/pdf/moc-66844-print-a4.pdf
"""

import sys
import math
import argparse
import fitz  # pymupdf

# A4 landscape in points
A4_W = 841.9
A4_H = 595.3

# A5 portrait in points
A5_W = 419.5
A5_H = 595.3


def main():
    parser = argparse.ArgumentParser(description="Pair A5 portrait pages onto A4 landscape sheets.")
    parser.add_argument("input",  help="Source PDF (A5 portrait pages)")
    parser.add_argument("output", help="Output PDF (A4 landscape)")
    args = parser.parse_args()

    src = fitz.open(args.input)
    out = fitz.open()

    total = len(src)
    sheets = math.ceil(total / 2)

    for sheet in range(sheets):
        out_page = out.new_page(width=A4_W, height=A4_H)

        left_idx  = sheet * 2
        right_idx = sheet * 2 + 1

        # Left page
        left_rect = fitz.Rect(0, 0, A5_W, A5_H)
        out_page.show_pdf_page(left_rect, src, left_idx)

        # Right page (if exists)
        if right_idx < total:
            right_rect = fitz.Rect(A4_W - A5_W, 0, A4_W, A5_H)
            out_page.show_pdf_page(right_rect, src, right_idx)

    out.save(args.output, garbage=4, deflate=True)
    print(f"Saved {len(out)} sheet(s) → {args.output}")


if __name__ == "__main__":
    main()
