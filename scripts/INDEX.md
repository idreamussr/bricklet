# Scripts Index

| File | Purpose | Usage |
|------|---------|-------|
| `webarchive_summarize.py` | Print structure of an Apple `.webarchive` binary plist — keys, MIME types, URLs, byte sizes | `python3 webarchive_summarize.py <file.webarchive>` |
| `webarchive_extract_url.py` | Decode the main resource URL and all query parameters from a `.webarchive` file | `python3 webarchive_extract_url.py <file.webarchive>` |
| `webarchive_download_pdf.sh` | Extract the embedded PDF URL from a `.webarchive` and download the PDF | `./webarchive_download_pdf.sh <file.webarchive> <output.pdf>` |
| `pdf_count_pages.py` | Count pages in a PDF file using raw byte matching, no external dependencies | `python3 pdf_count_pages.py <file.pdf>` |
