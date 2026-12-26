"""
Summarize the structure of an Apple .webarchive (binary plist) file.
Prints keys, MIME types, URLs, and byte sizes without dumping raw data.

Usage:
    python3 webarchive_summarize.py <file.webarchive>

Example:
    python3 webarchive_summarize.py moc/moc-66844.webarchive
"""

import sys
import plistlib


def summarize(obj, depth=0, max_depth=2):
    indent = "  " * depth
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(v, bytes):
                print(f"{indent}{k}: <bytes, {len(v)} bytes>")
            elif isinstance(v, (list, dict)):
                print(f"{indent}{k}:")
                if depth < max_depth:
                    summarize(v, depth + 1, max_depth)
            else:
                val = str(v)[:120]
                print(f"{indent}{k}: {val}")
    elif isinstance(obj, list):
        print(f"{indent}[list of {len(obj)} items]")
        if depth < max_depth:
            for i, item in enumerate(obj[:3]):
                print(f"{indent}  [{i}]:")
                summarize(item, depth + 2, max_depth)
            if len(obj) > 3:
                print(f"{indent}  ... and {len(obj) - 3} more")


def main():
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} <file.webarchive>", file=sys.stderr)
        sys.exit(1)
    with open(sys.argv[1], "rb") as f:
        data = plistlib.load(f)
    summarize(data)


if __name__ == "__main__":
    main()
