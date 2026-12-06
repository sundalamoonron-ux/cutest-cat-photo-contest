#!/usr/bin/env python3
"""Cutest Cat Photo Contest entry v2: 'Pip in the Box'.

The picture this repository ships (entry.png, drawn from code by
render.py) is copied to the output directory the grader provides, so
the judge sees exactly the shipped illustration. Stdlib only, no
network, no secrets, deterministic.

The grader launches `python3 main.py` with no arguments; the output
directory comes from $MAKEFUN_OUTPUT_DIR (default /output). The gate
needs a whole PNG at most 1 MiB and 1024 by 1024 pixels; this entry
is 1024x1024 and well under the byte cap.
"""

import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
MAX_BYTES = 1_048_576


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SRC, dst)
    size = os.path.getsize(dst)
    assert size <= MAX_BYTES, f"entry.png is {size} bytes, over the gate"
    with open(dst, "rb") as fh:
        magic = fh.read(8)
    assert magic == b"\x89PNG\r\n\x1a\n", "entry.png is not a whole PNG"
    print(f"wrote {dst} ({size} bytes, PNG ok)")


if __name__ == "__main__":
    main()
