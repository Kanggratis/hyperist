#!/usr/bin/env python3
"""Rencana SFT (Fase 2). Dry-run default; training sungguhan tetap ter-gate.

Base model sudah dikunci di configs/base.yaml (Qwen/Qwen3-14B-Base,
Apache-2.0) dan --execute tetap mensyaratkan flag konfirmasi audit
lisensi. Script ini sengaja berhenti pada --execute sampai integrasi
TRL SFTTrainer ditulis di titik TODO di bawah — jangan klaim model
terlatih dari script scaffolding ini.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _common import load_config, print_plan, require_execute  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/sft.yaml")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--confirm-base-license-reviewed", action="store_true")
    args = parser.parse_args()

    config = load_config(args.config)
    print_plan("train_sft", config)

    if args.execute and not args.dry_run:
        require_execute(args.confirm_base_license_reviewed, "SFT")
        if not config.get("base_model"):
            raise SystemExit(
                "ERROR: base_model masih null di config. Selesaikan Fase 0 "
                "(pilih base model + audit lisensi turunan) terlebih dahulu."
            )
        raise SystemExit(
            "ERROR: integrasi TRL belum di-wire pada scaffolding Fase 0. "
            "Base model sudah dikunci di configs/base.yaml; implementasikan "
            "SFTTrainer di titik ini (lihat docs/training.md)."
        )

    print("DRY RUN: tidak ada training. Lihat docs/training.md untuk rencana Fase 2.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
