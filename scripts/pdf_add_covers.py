"""
Prepend a front cover page and append a back cover page to a PDF,
with blank padding inserted before the back cover so it always lands
in the last booklet slot (sheet 1 front left, opposite the front cover).

Page order in output:
  [front-cover] [content pages] [blank × padding] [back-cover]

Total page count is padded to a multiple of 4, ensuring correct
booklet imposition where sheet 1 front = [back-cover, front-cover].

Requires: pymupdf (pip install pymupdf)

Usage:
    python3 pdf_add_covers.py <content.pdf> <source.pdf> <front_page> <back_page> <output.pdf>

    front_page / back_page: 1-indexed page numbers in source.pdf

Example:
    python3 pdf_add_covers.py moc/pdf/moc-66844-grid-6up.pdf moc/pdf/moc-66844-raw.pdf 1 53 moc/pdf/moc-66844-grid-6up-covers.pdf
"""

import math
import argparse
import fitz  # pymupdf

A5_W = 419.5
A5_H = 595.3


def image_clip_rect(page):
    images = page.get_images(full=True)
    if images:
        rects = page.get_image_rects(images[0][0])
        if rects:
            return rects[0]
    return page.rect


def render_cover(out, src, page_idx):
    """Add one cover page from src (0-indexed) as a full A5 page to out."""
    src_page = src[page_idx]
    clip = image_clip_rect(src_page)
    cover = out.new_page(width=A5_W, height=A5_H)
    cover.show_pdf_page(fitz.Rect(0, 0, A5_W, A5_H), src, page_idx, clip=clip)


def add_blank(out):
    out.new_page(width=A5_W, height=A5_H)


def main():
    parser = argparse.ArgumentParser(description="Add front/back covers to a PDF for booklet printing.")
    parser.add_argument("content",    help="Content PDF (grid pages)")
    parser.add_argument("source",     help="Source PDF containing cover pages")
    parser.add_argument("front_page", type=int, help="Front cover page number (1-indexed) in source")
    parser.add_argument("back_page",  type=int, help="Back cover page number (1-indexed) in source")
    parser.add_argument("output",     help="Output PDF")
    args = parser.parse_args()

    content = fitz.open(args.content)
    src     = fitz.open(args.source)
    out     = fitz.open()

    # 1. Front cover
    render_cover(out, src, args.front_page - 1)

    # 2. Content pages
    out.insert_pdf(content)

    # 3. Blank padding so total (including back cover) is a multiple of 4
    #    total = 1 (front) + len(content) + n_blanks + 1 (back) must be % 4 == 0
    total_before_back = 1 + len(content)
    n_blanks = (-(total_before_back + 1)) % 4   # blanks needed so total % 4 == 0
    for _ in range(n_blanks):
        add_blank(out)

    # 4. Back cover (now guaranteed to be in the last slot)
    render_cover(out, src, args.back_page - 1)

    n_content = len(content)
    n_total = len(out)
    print(f"Saved {n_total} pages (1 front + {n_content} content + {n_blanks} blank + 1 back) -> {args.output}")
    out.save(args.output, garbage=4, deflate=True)


if __name__ == "__main__":
    main()
