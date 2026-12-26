"""
Extract a page range from a PDF and save as a new file.
Requires: pypdf (pip install pypdf)

Usage:
    python3 pdf_extract_pages.py <input.pdf> <output.pdf> <start_page> <end_page>

    Pages are 1-indexed and the range is inclusive.

Example:
    python3 pdf_extract_pages.py moc/pdf/moc-66844.pdf moc/pdf/moc-66844-instructions.pdf 2 52
"""

import sys
from pypdf import PdfReader, PdfWriter


def main():
    if len(sys.argv) < 5:
        print(f"Usage: {sys.argv[0]} <input.pdf> <output.pdf> <start_page> <end_page>", file=sys.stderr)
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = sys.argv[2]
    start = int(sys.argv[3])
    end = int(sys.argv[4])

    reader = PdfReader(input_path)
    writer = PdfWriter()

    for i in range(start - 1, end):  # convert to 0-indexed
        writer.add_page(reader.pages[i])

    with open(output_path, "wb") as f:
        writer.write(f)

    print(f"Saved {len(writer.pages)} pages to {output_path}")


if __name__ == "__main__":
    main()
