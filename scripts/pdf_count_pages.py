"""
Count the number of pages in a PDF file using raw byte pattern matching.
No external dependencies required.

Usage:
    python3 pdf_count_pages.py <file.pdf>

Example:
    python3 pdf_count_pages.py moc/pdf/moc-66844-六足机器人.pdf
"""

import sys
import re


def main():
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} <file.pdf>", file=sys.stderr)
        sys.exit(1)

    with open(sys.argv[1], "rb") as f:
        content = f.read()

    pages = len(re.findall(b"/Type\\s*/Page[^s]", content))
    print(f"Pages: {pages}")


if __name__ == "__main__":
    main()
