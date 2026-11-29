#!/usr/bin/env python3
"""news-image-20261129 entrypoint.

Copies the pre-built front page (entry.png, 1024x1024, under 1 MiB)
to the grader's output directory. Deterministic: same bytes every run,
no network, stdlib only.
"""
import os
import shutil
import stat
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get(
        "OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SRC, dst)
    os.chmod(dst, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)
    print("wrote", dst)
    return 0


if __name__ == "__main__":
    sys.exit(main())
