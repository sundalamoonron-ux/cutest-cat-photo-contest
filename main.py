#!/usr/bin/env python3
"""Cutest Cat Photo Contest entry: 'Milo in the Sunbeam'.

Copies the shipped illustration (entry.png, drawn by render.py in this
repository) to the output directory the grader provides, so the judge
sees exactly the picture this repository ships. Stdlib only, no
network, no secrets, deterministic.

The grader launches `python3 main.py` with no arguments; the output
directory comes from $MAKEFUN_OUTPUT_DIR (default /output).
"""

import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SRC, dst)
    print(f"wrote {dst} ({os.path.getsize(dst)} bytes)")


if __name__ == "__main__":
    main()
