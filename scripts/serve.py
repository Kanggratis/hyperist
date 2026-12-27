#!/usr/bin/env python3
"""Rencana serving Fase 5. Dry-run default mencetak perintah per engine.

--execute hanya memeriksa binary engine + path weights tersedia; scaffolding
ini tidak mengunduh weights dan tidak memulai server permanen.
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _common import load_config, print_plan  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/serve.yaml")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--engine", default="llama_cpp", choices=["llama_cpp", "ollama", "vllm"])
    args = parser.parse_args()

    config = load_config(args.config)
    print_plan("serve", config)

    engine = (config.get("engines") or {}).get(args.engine) or {}
    binary = str(engine.get("binary", ""))
    engine_args = [str(a) for a in engine.get("args", [])]
    command = " ".join([binary, *engine_args]).strip()
    print(f"planned command ({args.engine}): {command}")

    if args.execute and not args.dry_run:
        if not binary or shutil.which(binary) is None:
            raise SystemExit(f"ERROR: binary engine tidak ditemukan: {binary or '(kosong)'}")
        model_path = Path(str(config.get("model_path", "")))
        if not model_path.exists():
            raise SystemExit(
                f"ERROR: weights tidak ditemukan: {model_path} "
                "(artefak Fase 5 belum ada — repo ini masih scaffolding)."
            )
        print("Engine + weights tersedia. Jalankan perintah di atas secara manual.")
        return 0

    print("DRY RUN: tidak ada server yang dimulai dan tidak ada weights yang diunduh.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
