"""Shared helpers for pipeline scripts. Stdlib-only fallback YAML loader."""

from __future__ import annotations

import json
import sys
from pathlib import Path


def load_config(path: str | Path) -> dict:
    path = Path(path)
    if not path.exists():
        raise SystemExit(f"config tidak ditemukan: {path}")
    try:
        import yaml  # type: ignore

        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        return data
    except ImportError:
        return _load_simple_yaml(path.read_text(encoding="utf-8"))


def _scalar(raw: str):
    raw = raw.strip()
    if raw in ("null", "~", ""):
        return None
    if raw in ("true", "false"):
        return raw == "true"
    try:
        return int(raw)
    except ValueError:
        pass
    try:
        return float(raw)
    except ValueError:
        pass
    if len(raw) >= 2 and raw[0] == raw[-1] and raw[0] in "\"'":
        return raw[1:-1]
    return raw


def _finalize(node):
    if isinstance(node, dict):
        if set(node) == {"_list"}:
            return node["_list"]
        return {k: _finalize(v) for k, v in node.items()}
    return node


def _load_simple_yaml(text: str) -> dict:
    """Minimal loader for this repo's simple nested configs (no anchors)."""
    root: dict = {}
    stack: list[tuple[int, dict]] = [(-1, root)]
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        i += 1
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        indent = len(line) - len(line.lstrip(" "))
        while stack and indent <= stack[-1][0]:
            stack.pop()
        parent = stack[-1][1]
        if stripped.startswith("- "):
            # Inline list values are handled at the key level; block lists unused here.
            parent.setdefault("_list", []).append(_scalar(stripped[2:]))
            continue
        key, _, value = stripped.partition(":")
        key = key.strip()
        value = value.split("  #")[0].strip()  # drop trailing comment
        if value == "":
            child: dict = {}
            parent[key] = child
            stack.append((indent, child))
        elif value.startswith("[") and value.endswith("]"):
            inner = value[1:-1].strip()
            parent[key] = [_scalar(v) for v in inner.split(",")] if inner else []
        else:
            parent[key] = _scalar(value)
    return _finalize(root)


def print_plan(title: str, config: dict) -> None:
    print(f"== {title} ==")
    print(json.dumps(config, indent=2, ensure_ascii=False, default=str))


def require_execute(confirm_flag: bool, what: str) -> None:
    if not confirm_flag:
        raise SystemExit(
            f"ERROR: {what} membutuhkan --confirm-base-license-reviewed "
            "(lisensi base model harus diaudit dulu — Fase 0)."
        )
