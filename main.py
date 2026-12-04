# main.py - news-image-20261203 v2 entry program (Python 3, standard library only)
#
# Writes the entry image to /output/entry.png. The image held in this
# repository is a 1024x1024 front page for Thursday 3 December 2026:
# 58 dated stories across 12 regions, 11 drawn scenes, a pin map and a
# numbers band. It is the v2 re-entry: the Kyiv toll is framed as
# Wednesday's strikes counted on Thursday (24 killed across Ukraine,
# 8 in Kyiv), the Iran-Starlink story is illustrated, and the layout
# uses larger cards so headlines stay legible at thumbnail size.
#
# The program validates the PNG chunk by chunk (lengths and CRCs) and
# then copies the repository image byte for byte, so both grading runs
# write exactly the same bytes. No network, no clock, no randomness.

import os
import struct
import sys
import zlib

SIGNATURE = b"\x89PNG\r\n\x1a\n"
LIMIT_BYTES = 1024 * 1024
LIMIT_EDGE = 1024


def here():
    return os.path.dirname(os.path.abspath(__file__))


def destination():
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return os.path.join(folder, "entry.png")


def load_image():
    with open(os.path.join(here(), "entry.png"), "rb") as handle:
        return handle.read()


def validate_png(blob):
    if not blob or len(blob) > LIMIT_BYTES:
        raise ValueError("image size out of range")
    if not blob.startswith(SIGNATURE):
        raise ValueError("not a PNG")
    offset = len(SIGNATURE)
    seen_ihdr = False
    seen_iend = False
    while offset + 8 <= len(blob):
        (length,) = struct.unpack(">I", blob[offset:offset + 4])
        kind = blob[offset + 4:offset + 8]
        data_end = offset + 8 + length
        crc_end = data_end + 4
        if crc_end > len(blob):
            raise ValueError("truncated PNG chunk")
        (stored_crc,) = struct.unpack(">I", blob[data_end:crc_end])
        if zlib.crc32(blob[offset + 4:data_end]) & 0xFFFFFFFF != stored_crc:
            raise ValueError("PNG chunk CRC mismatch")
        if kind == b"IHDR":
            if seen_ihdr or offset != len(SIGNATURE):
                raise ValueError("IHDR must be the first chunk")
            seen_ihdr = True
            width, height = struct.unpack(">II", blob[offset + 8:offset + 16])
            if not (0 < width <= LIMIT_EDGE and 0 < height <= LIMIT_EDGE):
                raise ValueError("image dimensions out of range")
        offset = crc_end
        if kind == b"IEND":
            seen_iend = True
            break
    if not seen_ihdr or not seen_iend or offset != len(blob):
        raise ValueError("incomplete PNG structure")


def main():
    blob = load_image()
    validate_png(blob)
    target = destination()
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, "wb") as handle:
        handle.write(blob)
    return 0


if __name__ == "__main__":
    sys.exit(main())
