#!/usr/bin/env python3
"""Periksa lingkungan Fase 0. Tidak mengunduh atau melatih apa pun."""

from __future__ import annotations

import importlib.util
import platform
import sys


def main() -> int:
    print("== environment check ==")
    print(f"python: {sys.version.split()[0]} ({platform.system()} {platform.machine()})")
    if sys.version_info < (3, 10):
        print("WARNING: butuh Python >= 3.10")
    for mod in ("yaml", "torch", "transformers", "trl", "datasets"):
        found = importlib.util.find_spec(mod) is not None
        print(f"{mod}: {'installed' if found else 'not installed (ok untuk dry-run)'}")
    try:
        import torch

        print(f"cuda available: {torch.cuda.is_available()}")
        if torch.cuda.is_available():
            print(f"gpu: {torch.cuda.get_device_name(0)}")
    except ImportError:
        print("gpu: tidak diketahui (torch belum terpasang)")
    print("OK: lingkungan cukup untuk dry-run pipeline.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
