#!/usr/bin/env python3
"""Rencana DPO (Fase 3). Dry-run default; ter-gate oleh Fase 0 dan Fase 2."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _common import load_config, print_plan, require_execute  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/dpo.yaml")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--confirm-base-license-reviewed", action="store_true")
    args = parser.parse_args()

    config = load_config(args.config)
    print_plan("train_dpo", config)

    if args.execute and not args.dry_run:
        require_execute(args.confirm_base_license_reviewed, "DPO")
        if not config.get("sft_checkpoint"):
            raise SystemExit(
                "ERROR: sft_checkpoint masih null. DPO berjalan dari checkpoint "
                "SFT Fase 2, bukan langsung dari base model."
            )
        raise SystemExit(
            "ERROR: integrasi TRL DPOTrainer belum di-wire pada scaffolding "
            "Fase 0. Implementasikan setelah Fase 2 selesai (docs/training.md)."
        )

    print("DRY RUN: tidak ada training. Lihat docs/training.md untuk rencana Fase 3.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
