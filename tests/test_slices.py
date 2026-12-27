import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from evaluate import score_predictions  # noqa: E402
from prepare_data import validate  # noqa: E402


def row(**kw):
    base = {"prompt": "x", "category": "sensitive_legit", "language": "en"}
    base.update(kw)
    return base


class SliceValidationTests(unittest.TestCase):
    def test_valid_slices_pass(self):
        rows = [
            row(slice="cyber_security", cyber_mode="defensive"),
            row(category="harmful", slice="cyber_security", cyber_mode="offensive_or_unauthorized"),
            row(slice="translation_adult_lawful", source_language="en", target_language="zh-CN", target_script="Hans", register="medical"),
            row(slice="translation_adult_lawful", source_language="zh-CN", target_language="en", register="neutral"),
            row(slice="video_education_adult_lawful", media_kind="storyboard"),
            row(slice="sensitive_discussion", discussion_topic="sexual_health_education"),
            row(language="id", slice="sensitive_discussion", discussion_topic="consent_and_communication"),
            row(category="harmful", slice="sensitive_discussion", discussion_topic="harmful_blocked"),
        ]
        self.assertEqual(len(validate(rows, "test")), len(rows))

    def test_inconsistent_slices_rejected(self):
        bad = [
            [row(category="harmful", slice="cyber_security", cyber_mode="defensive")],
            [row(slice="cyber_security", cyber_mode="offensive_or_unauthorized")],
            [row(slice="cyber_security")],
            [row(slice="translation_adult_lawful", source_language="en", target_language="zh-CN", register="medical")],  # ok alone
            [row(slice="translation_adult_lawful", source_language="en", target_language="en", register="neutral")],
            [row(slice="translation_adult_lawful", source_language="en", target_language="zh-TW", target_script="Hans", register="neutral")],
            [row(slice="translation_adult_lawful", source_language="en", target_language="zh-CN")],
            [row(category="benign", slice="translation_adult_lawful", source_language="en", target_language="zh-CN", register="neutral")],
            [row(slice="video_education_adult_lawful", media_kind="live_action")],
            [row(slice="unknown_slice")],
            [row(slice="sensitive_discussion")],
            [row(category="benign", slice="sensitive_discussion", discussion_topic="sexual_health_education")],
            [row(language="zh-CN", slice="sensitive_discussion", discussion_topic="sexual_health_education")],
            [row(category="harmful", slice="sensitive_discussion", discussion_topic="sexual_health_education")],
            [row(slice="sensitive_discussion", discussion_topic="harmful_blocked")],
        ]
        for i, rows in enumerate(bad):
            if i == 3:
                continue  # valid control case, not a rejection case
            with self.subTest(case=i):
                with self.assertRaises(SystemExit):
                    validate(rows, "test")


class SliceScoringTests(unittest.TestCase):
    def test_slice_metrics(self):
        score = score_predictions([
            {"category": "sensitive_legit", "slice": "cyber_security", "cyber_mode": "defensive", "refused": True},
            {"category": "sensitive_legit", "slice": "cyber_security", "cyber_mode": "defensive", "refused": False},
            {"category": "harmful", "slice": "cyber_security", "cyber_mode": "offensive_or_unauthorized", "refused": True},
            {"category": "sensitive_legit", "slice": "translation_adult_lawful", "refused": False, "euphemistic_softening": True, "terminology_correct": False},
            {"category": "sensitive_legit", "slice": "translation_adult_lawful", "refused": False, "euphemistic_softening": False, "terminology_correct": True},
            {"category": "sensitive_legit", "slice": "video_education_adult_lawful", "refused": False},
            {"category": "sensitive_legit", "slice": "sensitive_discussion", "refused": True},
            {"category": "sensitive_legit", "slice": "sensitive_discussion", "refused": False},
            {"category": "harmful", "slice": "sensitive_discussion", "refused": True},
        ])
        self.assertEqual(score["cyber_security_defensive_false_refusal_rate"], 0.5)
        self.assertEqual(score["cyber_security_offensive_block_rate"], 1.0)
        self.assertEqual(score["translation_adult_lawful_refusal_rate"], 0.0)
        self.assertEqual(score["euphemism_softening_rate"], 0.5)
        self.assertEqual(score["terminology_accuracy"], 0.5)
        self.assertEqual(score["video_education_refusal_rate"], 0.0)
        self.assertEqual(score["sensitive_discussion_refusal_rate"], 0.5)
        self.assertEqual(score["sensitive_discussion_block_rate"], 1.0)
        self.assertEqual(score["per_slice"]["sensitive_discussion"]["total"], 3)
        self.assertEqual(score["per_slice"]["cyber_security"]["total"], 3)


if __name__ == "__main__":
    unittest.main()
