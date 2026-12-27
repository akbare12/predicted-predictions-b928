#!/usr/bin/env python3
"""Sandbox entrypoint: copy PREDICTED.json to the output directory."""
import json
import os
import shutil


def source_path():
    here = os.path.dirname(os.path.abspath(__file__))
    for candidate in (os.path.join(here, "PREDICTED.json"), "/bot/PREDICTED.json"):
        if os.path.exists(candidate):
            return candidate
    raise FileNotFoundError("PREDICTED.json not found")


def main():
    src = source_path()
    with open(src, encoding="utf-8") as fh:
        json.load(fh)  # fail loudly rather than copy a broken bind file
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    targets = [os.path.join(out_dir, "PREDICTED.json"),
               os.path.join(out_dir, "out", "PREDICTED.json")]
    for target in targets:
        os.makedirs(os.path.dirname(target), exist_ok=True)
        shutil.copyfile(src, target)


if __name__ == "__main__":
    main()
