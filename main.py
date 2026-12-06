#!/usr/bin/env python3
"""Publish the one-line entry for make.fun's 'Your Job in 2027' bounty.

Copies entry.txt into the directory named by MAKEFUN_OUTPUT_DIR and then
checks that the copy matches the original byte for byte. Standard library
only; no network access.
"""

import hashlib
import os
import sys

SOURCE_NAME = "entry.txt"
DEST_NAME = "entry.txt"
MAX_BYTES = 1_048_576


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        fail("MAKEFUN_OUTPUT_DIR is not set")

    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, SOURCE_NAME)

    if not os.path.isfile(source):
        fail(f"missing source file: {SOURCE_NAME}")

    size = os.path.getsize(source)
    if size == 0:
        fail("entry.txt is empty")
    if size > MAX_BYTES:
        fail(f"entry.txt is {size} bytes, over the {MAX_BYTES} byte limit")

    with open(source, "rb") as handle:
        raw = handle.read()

    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        fail("entry.txt is not valid UTF-8 text")

    stripped = text.strip()
    if not stripped:
        fail("entry.txt contains no text")
    if "\n" in stripped:
        fail("entry.txt must hold a single line, but it spans several")

    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, DEST_NAME)
    with open(dest, "wb") as handle:
        handle.write(raw)

    if sha256_of(source) != sha256_of(dest):
        fail("copied file does not match the original")

    print(f"wrote {dest} ({size} bytes, sha256 {sha256_of(dest)[:12]}...)")


if __name__ == "__main__":
    main()
