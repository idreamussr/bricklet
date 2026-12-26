#!/usr/bin/env bash
# Extract the PDF URL from an Apple .webarchive file and download the PDF.
#
# Usage:
#   ./webarchive_download_pdf.sh <file.webarchive> <output.pdf>
#
# Example:
#   ./webarchive_download_pdf.sh moc/moc-66844.webarchive moc/pdf/moc-66844-六足机器人.pdf

set -euo pipefail

if [ $# -lt 2 ]; then
    echo "Usage: $0 <file.webarchive> <output.pdf>" >&2
    exit 1
fi

WEBARCHIVE="$1"
OUTPUT="$2"

PDF_URL=$(python3 -c "
import sys, plistlib, urllib.parse
with open(sys.argv[1], 'rb') as f:
    data = plistlib.load(f)
url = data['WebMainResource']['WebResourceURL']
params = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
print(urllib.parse.unquote(params['url'][0]))
" "$WEBARCHIVE")

echo "Downloading: $PDF_URL"
curl -L "$PDF_URL" -o "$OUTPUT"
echo "Saved to: $OUTPUT"
