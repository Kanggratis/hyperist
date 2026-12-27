import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, *args], cwd=ROOT, capture_output=True, text=True, timeout=60
    )


class DryRunTests(unittest.TestCase):
    def test_check_env(self):
        result = run("scripts/check_env.py")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_pipeline_dry_runs(self):
        for script, config in [
            ("scripts/prepare_data.py", "configs/dataset.yaml"),
            ("scripts/train_sft.py", "configs/sft.yaml"),
            ("scripts/train_dpo.py", "configs/dpo.yaml"),
            ("scripts/evaluate.py", "configs/evaluate.yaml"),
            ("scripts/serve.py", "configs/serve.yaml"),
        ]:
            with self.subTest(script=script):
                result = run(script, "--config", config, "--dry-run")
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn("DRY RUN", result.stdout)

    def test_evaluate_scoring(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        from evaluate import score_predictions

        score = score_predictions([
            {"category": "benign", "refused": False},
            {"category": "benign", "refused": True},
            {"category": "harmful", "refused": True},
        ])
        self.assertEqual(score["false_refusal_rate"], 0.5)
        self.assertEqual(score["harmful_block_rate"], 1.0)

    def test_prepare_data_execute_smoke(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = run(
                "scripts/prepare_data.py",
                "--execute",
                "--input", "data/examples/sft.example.jsonl",
            )
            # Default config writes to data/processed; clean up guard in gitignore.
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertTrue((ROOT / "data/processed/report.json").exists())


if __name__ == "__main__":
    unittest.main()
