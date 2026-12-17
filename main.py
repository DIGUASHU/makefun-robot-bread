"""One Image: A Friendly Robot Trying to Bake Bread.

Writes the entry picture to entry.png inside the output directory:
$MAKEFUN_OUTPUT_DIR when set, otherwise /output (the grader's path),
falling back to ./output for a plain local run. The shipped picture is
a 1024x1024 JPEG (the rules accept a whole PNG or JPEG at
/output/entry.png, at most 1 MiB); it shows a tiny flour-dusted kitchen
robot proudly hoisting a hilariously lopsided sourdough loaf bigger
than itself.
"""

import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "robot-bread.jpg")
MAX_BYTES = 1024 * 1024
EXPECTED_SIZE = (1024, 1024)


def output_dir():
    """Pick the directory the grader will read entry.png from."""
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        return env_dir
    if os.path.isdir("/output") or os.access("/", os.W_OK):
        return "/output"
    return os.path.join(HERE, "output")


def jpeg_size(data):
    """Return (width, height) parsed from JPEG SOF markers."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("source picture is not a JPEG")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError("corrupt JPEG marker stream")
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[pos + 5 : pos + 9])
            return width, height
        length = struct.unpack(">H", data[pos + 2 : pos + 4])[0]
        pos += 2 + length
    raise ValueError("no JPEG frame header found")


def main():
    with open(SOURCE, "rb") as fh:
        data = fh.read()
    if len(data) > MAX_BYTES:
        raise ValueError(f"picture is {len(data)} bytes, over the 1 MiB cap")
    size = jpeg_size(data)
    if size != EXPECTED_SIZE:
        raise ValueError(f"picture is {size[0]}x{size[1]}, expected 1024x1024")
    if data[-2:] != b"\xff\xd9":
        raise ValueError("picture is truncated (no JPEG end marker)")

    dest_dir = output_dir()
    os.makedirs(dest_dir, exist_ok=True)
    dest = os.path.join(dest_dir, "entry.png")
    shutil.copyfile(SOURCE, dest)

    with open(dest, "rb") as fh:
        written = fh.read()
    if written != data:
        raise ValueError("written entry.png does not match the source picture")
    print(f"wrote {dest}: {len(written)} bytes, {size[0]}x{size[1]} JPEG")
    return 0


if __name__ == "__main__":
    sys.exit(main())
