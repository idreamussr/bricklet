# Scripts Index

| File | Purpose | Usage |
|------|---------|-------|
| `webarchive_summarize.py` | Print structure of an Apple `.webarchive` binary plist — keys, MIME types, URLs, byte sizes | `python3 webarchive_summarize.py <file.webarchive>` |
| `webarchive_extract_url.py` | Decode the main resource URL and all query parameters from a `.webarchive` file | `python3 webarchive_extract_url.py <file.webarchive>` |
| `webarchive_download_pdf.sh` | Extract the embedded PDF URL from a `.webarchive` and download the PDF | `./webarchive_download_pdf.sh <file.webarchive> <output.pdf>` |
| `pdf_extract_pages.py` | Extract a page range from a PDF into a new file (requires pypdf) | `python3 pdf_extract_pages.py <input.pdf> <output.pdf> <start> <end>` |
| `pdf_count_pages.py` | Count pages in a PDF file using raw byte matching, no external dependencies | `python3 pdf_count_pages.py <file.pdf>` |
| `pdf_combine_pages_grid.py` | Combine single-image PDF pages into an A5 grid (4-up or 6-up, requires pymupdf) | `python3 pdf_combine_pages_grid.py <input.pdf> <output.pdf> [--per-page 4\|6] [--cols 2]` |
| `pdf_a5_pair_to_a4.py` | Place pairs of A5 portrait pages side by side on A4 landscape sheets for printing | `python3 pdf_a5_pair_to_a4.py <input.pdf> <output.pdf>` |
| `build_print_pdf.sh` | **Full pipeline:** webarchive → download → extract pages → 6-up grid → A4 print PDF | `./build_print_pdf.sh <file.webarchive> <start> <end> <output_dir>` |
| `pdf_booklet_impose.py` | Impose A5 pages onto A4 duplex sheets in booklet/signature order for saddle-stitching | `python3 pdf_booklet_impose.py <input.pdf> <output.pdf>` |
| `pdf_add_covers.py` | Prepend front cover and append back cover (from source PDF) to a content PDF | `python3 pdf_add_covers.py <content.pdf> <source.pdf> <front_page> <back_page> <output.pdf>` |
| `booklet.sh` | Convenience wrapper: impose any PDF into booklet order, output defaults to same dir | `./booklet.sh <input.pdf> [output.pdf]` |
