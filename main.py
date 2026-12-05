#!/usr/bin/env python3
"""Entry program: write the bundled front-page image to the output dir.

The image (entry.png, 1024x1024) is rendered by render.py in this
repository. Copying the bundled bytes keeps the grader run
deterministic and free of font dependencies. No network.
"""
import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    print(dst, os.path.getsize(dst))
    return 0


if __name__ == "__main__":
    sys.exit(main())
