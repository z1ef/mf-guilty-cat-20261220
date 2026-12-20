#!/usr/bin/env python3
"""Caught Red-Handed: The Guilty Cat (v2).

The gag: the cat has appointed itself detective. Wearing a tiny
deerstalker and holding a magnifying glass, it points an accusing paw
at a spotless, bewildered puppy — while coffee is splashed across its
own face, dripping off its own paw under the lens, and the freshly
knocked-over teal mug lies on its side right beside it, its spill
spreading across the table to the cat's feet. The alibi is the joke;
the evidence is all over the detective.

This program writes the finished 1024x1024 illustration (shipped in
this repository as entry_image.png, a 256-colour quantized PNG well
under the 1 MiB gate) to /output/entry.png. The copy is byte-exact,
so every run produces identical output. No network, no third-party
dependencies, and nothing touches the output directory itself beyond
writing the one entry file.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

HERE = os.path.dirname(os.path.abspath(__file__))
ASSET = os.path.join(HERE, "entry_image.png")

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_SIZE = (1024, 1024)
MAX_BYTES = 1024 * 1024  # the gate's 1 MiB cap
CHUNK = 65536


def check_asset(path):
    """Refuse to ship anything the gate would reject.

    Verifies the PNG signature, that the IHDR declares exactly
    1024x1024, and that the file fits the 1 MiB cap, so a damaged
    or swapped asset fails loudly here instead of writing an
    invalid entry.
    """
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise ValueError(f"asset is {size} bytes, over the 1 MiB gate")
    with open(path, "rb") as f:
        header = f.read(24)
    if len(header) < 24 or header[:8] != PNG_SIGNATURE:
        raise ValueError("asset is not a PNG")
    width, height = struct.unpack(">II", header[16:24])
    if (width, height) != EXPECTED_SIZE:
        raise ValueError(f"asset is {width}x{height}, expected 1024x1024")
    return size


def main():
    check_asset(ASSET)

    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    # Stream the asset out byte-exact in chunks; the bytes written
    # are the asset's bytes, so repeated runs are identical.
    with open(ASSET, "rb") as src, open(
        os.path.join(out_dir, "entry.png"), "wb"
    ) as dst:
        while True:
            block = src.read(CHUNK)
            if not block:
                break
            dst.write(block)


if __name__ == "__main__":
    main()
