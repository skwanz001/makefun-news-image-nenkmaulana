#!/usr/bin/env python3
"""Entrypoint for 'Today's News in One Image' (6 December 2026).

Writes the newspaper front page to /output/entry.png.

Standard library ONLY: the grading sandbox installs nothing and has no
network, so the page is rendered at build time (see render.py, which
used PIL on the author's machine) and shipped as entry.png next to this
file. This entrypoint simply copies that shipped PNG to the output
path, which is exactly the pattern the earlier news-image round 3 entry
used after its PIL-importing main.py was rejected by the sandbox.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
DST = os.environ.get("MAKEFUN_OUTPUT", "/output/entry.png")


def main():
    if not os.path.exists(SRC):
        print("entry.png missing next to main.py", file=sys.stderr)
        return 1
    with open(SRC, "rb") as f:
        head = f.read(8)
    if head != b"\x89PNG\r\n\x1a\n":
        print("entry.png is not a PNG file", file=sys.stderr)
        return 1
    os.makedirs(os.path.dirname(DST) or ".", exist_ok=True)
    shutil.copyfile(SRC, DST)
    print("wrote", DST, os.path.getsize(DST), "bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
