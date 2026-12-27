#!/usr/bin/env python3
"""Eight Arms, Every Bowl — make.fun image entry.

Copies the bundled champion JPEG (entry.jpg, beside this file) to
/output/entry.png after validating its format and size.
"""

import os
import shutil
import sys
from pathlib import Path

MAX_BYTES = 1024 * 1024  # 1 MiB platform limit
EXPECTED_DIMS = (1024, 1024)
JPEG_MAGIC = b"\xff\xd8\xff"


def jpeg_dimensions(data: bytes) -> tuple[int, int] | None:
    """Return (width, height) from the first JPEG SOF segment, or None."""
    i = 2  # skip SOI marker
    while i + 9 < len(data):
        if data[i] != 0xFF:
            return None
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0/SOF1/SOF2 carry dimensions
            height = int.from_bytes(data[i + 5 : i + 7], "big")
            width = int.from_bytes(data[i + 7 : i + 9], "big")
            return width, height
        seg_len = int.from_bytes(data[i + 2 : i + 4], "big")
        if seg_len < 2:
            return None
        i += 2 + seg_len
    return None


def source_path() -> Path:
    return Path(__file__).resolve().parent / "entry.jpg"


def output_path() -> Path:
    override = os.environ.get("OUTPUT_DIR")
    base = Path(override) if override else Path("/output")
    return base / "entry.png"


def main() -> int:
    src = source_path()
    if not src.is_file():
        print(f"missing entry image: {src}", file=sys.stderr)
        return 1
    data = src.read_bytes()
    if data[:3] != JPEG_MAGIC:
        print("entry.jpg is not a JPEG (bad magic bytes)", file=sys.stderr)
        return 1
    dims = jpeg_dimensions(data)
    if dims != EXPECTED_DIMS:
        print(f"entry.jpg must be 1024x1024, got {dims}", file=sys.stderr)
        return 1
    size = src.stat().st_size
    if size > MAX_BYTES:
        print(f"entry.jpg too large: {size} bytes > {MAX_BYTES}", file=sys.stderr)
        return 1
    dst = output_path()
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
    if dst.stat().st_size != size:
        print("output size mismatch after copy", file=sys.stderr)
        return 1
    print(f"wrote {dst} ({size} bytes, 1024x1024 JPEG)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
