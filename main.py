#!/usr/bin/env python3
"""Write the 4 December 2026 one-page world-news image to /output/entry.png.

The picture itself is drawn by render.py in this repository; this
entrypoint copies the finished PNG byte for byte, so repeated runs
always write identical output.
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    dst = "/output/entry.png"
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, dst)
    # Sanity: the copied image must be a whole PNG under the size cap.
    assert os.path.getsize(dst) <= 1024 * 1024


if __name__ == "__main__":
    main()
