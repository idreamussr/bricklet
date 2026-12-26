"""
Prepend a front cover page and append a back cover page to a PDF.
Cover pages are taken from a source PDF (typically the raw download) and
rendered full-page at A5 size, clipped to the image bounds (strips margins).

Requires: pymupdf (pip install pymupdf)

Usage:
    python3 pdf_add_covers.py <content.pdf> <source.pdf> <front_page> <back_page> <output.pdf>

    front_page / back_page: 1-indexed page numbers in source.pdf

Example:
    python3 pdf_add_covers.py moc/pdf/moc-66844-grid-6up.pdf moc/pdf/moc-66844-raw.pdf 1 53 moc/pdf/moc-66844-grid-6up-covers.pdf
"""

import sys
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
    dest = fitz.Rect(0, 0, A5_W, A5_H)
    cover = out.new_page(width=A5_W, height=A5_H)
    cover.show_pdf_page(dest, src, page_idx, clip=clip)
    return cover


def main():
    parser = argparse.ArgumentParser(description="Add front/back covers to a PDF.")
    parser.add_argument("content",    help="Content PDF (grid pages)")
    parser.add_argument("source",     help="Source PDF containing cover pages")
    parser.add_argument("front_page", type=int, help="Front cover page number (1-indexed) in source")
    parser.add_argument("back_page",  type=int, help="Back cover page number (1-indexed) in source")
    parser.add_argument("output",     help="Output PDF")
    args = parser.parse_args()

    content = fitz.open(args.content)
    src     = fitz.open(args.source)
    out     = fitz.open()

    # Front cover
    render_cover(out, src, args.front_page - 1)

    # Content pages
    out.insert_pdf(content)

    # Back cover
    render_cover(out, src, args.back_page - 1)

    out.save(args.output, garbage=4, deflate=True)
    print(f"Saved {len(out)} pages (front cover + {len(content)} content + back cover) -> {args.output}")


if __name__ == "__main__":
    main()
