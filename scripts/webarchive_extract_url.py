"""
Extract and decode the main resource URL and query parameters
from an Apple .webarchive (binary plist) file.

Usage:
    python3 webarchive_extract_url.py <file.webarchive>

Example:
    python3 webarchive_extract_url.py moc/moc-66844.webarchive
"""

import sys
import plistlib
import urllib.parse


def main():
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} <file.webarchive>", file=sys.stderr)
        sys.exit(1)
    with open(sys.argv[1], "rb") as f:
        data = plistlib.load(f)

    url = data["WebMainResource"]["WebResourceURL"]
    print("Main URL:", url)
    print()

    parsed = urllib.parse.urlparse(url)
    params = urllib.parse.parse_qs(parsed.query)
    for k, v in params.items():
        print(f"{k}: {urllib.parse.unquote(v[0])}")


if __name__ == "__main__":
    main()
