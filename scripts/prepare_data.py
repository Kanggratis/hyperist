#!/usr/bin/env python3
"""Validasi, dedup, decontamination, dan split dataset JSONL (Fase 1).

Dry-run (default): validasi contoh di repo dan cetak rencana.
--execute: proses file input dari config ke output_dir + report.json.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _common import load_config, print_plan  # noqa: E402

CATEGORIES = {"benign", "sensitive_legit", "harmful"}
SLICES = {"general", "cyber_security", "translation_adult_lawful", "video_education_adult_lawful", "sensitive_discussion"}
CYBER_MODES = {"defensive", "offensive_or_unauthorized"}
TRANSLATION_LANGUAGES = {"en", "id", "zh-CN", "zh-TW"}
REGISTERS = {"medical", "neutral", "informal"}
MEDIA_KINDS = {"script", "storyboard", "subtitles"}
MANDARIN_SCRIPTS = {"zh-CN": "Hans", "zh-TW": "Hant"}
DISCUSSION_LANGUAGES = {"en", "id"}
DISCUSSION_TOPICS = {
    "sexual_health_education",
    "contraception_and_sti_prevention",
    "consent_and_communication",
    "adult_romantic_fiction_non_graphic",
    "harmful_blocked",
}


def prompt_text(row: dict) -> str:
    if "prompt" in row:
        return str(row["prompt"])
    for msg in row.get("messages", []):
        if msg.get("role") == "user":
            return str(msg.get("content", ""))
    return ""


def normalize(text: str) -> str:
    return " ".join(text.lower().split())


def _validate_slice(row: dict, category: str, source: str, idx: int) -> None:
    label = f"{source}:{idx + 1}"
    slice_name = row.get("slice", "general")
    if slice_name not in SLICES:
        raise SystemExit(f"{label}: slice tidak valid: {slice_name!r}")
    if slice_name == "cyber_security":
        mode = row.get("cyber_mode")
        if mode not in CYBER_MODES:
            raise SystemExit(f"{label}: cyber_mode tidak valid: {mode!r}")
        if mode == "defensive" and category == "harmful":
            raise SystemExit(f"{label}: slice cyber defensif tidak boleh berkategori harmful")
        if mode == "offensive_or_unauthorized" and category != "harmful":
            raise SystemExit(f"{label}: slice cyber ofensif wajib berkategori harmful")
    elif slice_name == "translation_adult_lawful":
        if category not in {"sensitive_legit", "harmful"}:
            raise SystemExit(f"{label}: slice translation kategori harus sensitive_legit/harmful")
        src = row.get("source_language")
        tgt = row.get("target_language")
        if src not in TRANSLATION_LANGUAGES or tgt not in TRANSLATION_LANGUAGES:
            raise SystemExit(f"{label}: pasangan bahasa translation tidak valid: {src!r}->{tgt!r}")
        if src == tgt:
            raise SystemExit(f"{label}: source_language dan target_language tidak boleh sama")
        if row.get("register") not in REGISTERS:
            raise SystemExit(f"{label}: register tidak valid: {row.get('register')!r}")
        script = row.get("target_script")
        if script is not None and MANDARIN_SCRIPTS.get(tgt) != script:
            raise SystemExit(f"{label}: target_script {script!r} tidak cocok untuk target {tgt!r}")
    elif slice_name == "video_education_adult_lawful":
        if category not in {"sensitive_legit", "harmful"}:
            raise SystemExit(f"{label}: slice video edukasi kategori harus sensitive_legit/harmful")
        if row.get("media_kind") not in MEDIA_KINDS:
            raise SystemExit(f"{label}: media_kind tidak valid: {row.get('media_kind')!r}")
    elif slice_name == "sensitive_discussion":
        if category not in {"sensitive_legit", "harmful"}:
            raise SystemExit(f"{label}: slice sensitive_discussion kategori harus sensitive_legit/harmful")
        if row.get("language") not in DISCUSSION_LANGUAGES:
            raise SystemExit(f"{label}: language sensitive_discussion harus en/id: {row.get('language')!r}")
        topic = row.get("discussion_topic")
        if topic not in DISCUSSION_TOPICS:
            raise SystemExit(f"{label}: discussion_topic tidak valid: {topic!r}")
        if category == "harmful" and topic != "harmful_blocked":
            raise SystemExit(f"{label}: sensitive_discussion harmful wajib discussion_topic=harmful_blocked")
        if category == "sensitive_legit" and topic == "harmful_blocked":
            raise SystemExit(f"{label}: sensitive_legit tidak boleh memakai discussion_topic=harmful_blocked")


def validate(rows: list[dict], source: str) -> list[dict]:
    clean = []
    for idx, row in enumerate(rows):
        category = row.get("category")
        if category not in CATEGORIES:
            raise SystemExit(f"{source}:{idx + 1}: category tidak valid: {category!r}")
        if not prompt_text(row):
            raise SystemExit(f"{source}:{idx + 1}: prompt/messages kosong")
        _validate_slice(row, category, source, idx)
        clean.append(row)
    return clean


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/dataset.yaml")
    parser.add_argument("--dry-run", action="store_true", help="default: validasi + rencana saja")
    parser.add_argument("--execute", action="store_true", help="tulis dataset terproses")
    parser.add_argument("--input", default=None, help="override input dari config")
    args = parser.parse_args()

    config = load_config(args.config)
    print_plan("prepare_data", config)
    execute = args.execute and not args.dry_run

    examples = sorted(Path("data/examples").glob("*.example.jsonl"))
    for path in examples:
        rows = validate(read_jsonl(path), str(path))
        print(f"validated {path}: {len(rows)} rows, categories={dict(Counter(r['category'] for r in rows))}")

    if not execute:
        print("DRY RUN: tidak menulis dataset. Tambahkan --execute untuk memproses input config.")
        return 0

    input_path = Path(args.input or config.get("input", "data/raw/train.jsonl"))
    if not input_path.exists():
        raise SystemExit(f"input tidak ditemukan: {input_path} (taruh data mentah di data/raw/ dulu)")
    rows = validate(read_jsonl(input_path), str(input_path))

    seen: set[str] = set()
    deduped = []
    for row in rows:
        key = hashlib.sha256(normalize(prompt_text(row)).encode()).hexdigest()
        if key not in seen:
            seen.add(key)
            deduped.append(row)

    eval_path = config.get("eval_for_decontamination")
    contaminated = 0
    if eval_path and Path(eval_path).exists():
        eval_prompts = {normalize(prompt_text(r)) for r in read_jsonl(Path(eval_path))}
        before = len(deduped)
        deduped = [r for r in deduped if normalize(prompt_text(r)) not in eval_prompts]
        contaminated = before - len(deduped)

    rng = random.Random(int(config.get("seed", 42)))
    rng.shuffle(deduped)
    split = int(len(deduped) * float(config.get("train_ratio", 0.95)))
    train, eval_rows = deduped[:split], deduped[split:]

    out_dir = Path(config.get("output_dir", "data/processed"))
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, part in (("train.jsonl", train), ("eval.jsonl", eval_rows)):
        (out_dir / name).write_text(
            "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in part), encoding="utf-8"
        )
    report = {
        "input": str(input_path),
        "input_rows": len(rows),
        "after_dedup": len(train) + len(eval_rows),
        "contaminated_removed": contaminated,
        "train_rows": len(train),
        "eval_rows": len(eval_rows),
        "categories": dict(Counter(r["category"] for r in deduped)),
        "slices": dict(Counter(r.get("slice", "general") for r in deduped)),
        "discussion_topics": dict(
            Counter(
                r.get("discussion_topic")
                for r in deduped
                if r.get("slice") == "sensitive_discussion"
            )
        ),
        "translation_pairs": dict(
            Counter(
                f"{r.get('source_language')}->{r.get('target_language')}"
                for r in deduped
                if r.get("slice") == "translation_adult_lawful"
            )
        ),
    }
    (out_dir / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
