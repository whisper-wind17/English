"""Stage A production cards keep English answers and optional help out of first view."""
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from check_klose_expressions_release_ready import check_front


class ExpressionFrontTests(unittest.TestCase):
    def test_situation_dialogue_and_optional_vocabulary(self):
        for prompt, hint, target in [
            ("朋友摔了一跤。快问他有没有事！", "", "Are you all right?"),
            ("说说这里有什么。", "词语：恐龙 · dinosaur　展厅 · hall", "There is a dinosaur in this hall."),
            ("对方说：“Where did you go?”　告诉他你去了西安。", "对方说的是“你去了哪儿？”", "I went to Xi'an."),
            ("对方说：“Where did you go?”　告诉他你去了西安。", "对方说的是“你去了哪儿？”　词语：西安 · Xi'an", "I went to Xi'an."),
        ]:
            with self.subTest(hint=hint):
                check_front(prompt, hint, target, "fixture")

    def test_reject_legacy_cues_broken_help_and_revealed_answer(self):
        for prompt, hint, problem in [
            ("问问他。", "person: your mother", "optional word"),
            ("对方说：“Hello!” 接一句。", "对方说的是“你好！”", "dialogue prompt"),
            ("对方说：“Hello!”　接一句。", "词语：朋友 · friend", "dialogue meaning"),
            ("对方说：“Hello!”　接一句。", "对方说的是“你好！” 词语：朋友 · friend", "dialogue meaning"),
            ("问问他。", "词语：谁 · who　词语：什么 · what", "optional word"),
            ("问问他。", "词语：为什么 · why", "full target"),
            ("对方说：“Why?”　接一句。", "对方说的是“为什么？”", "full target"),
        ]:
            with self.subTest(prompt=prompt, hint=hint), self.assertRaisesRegex(SystemExit, problem):
                check_front(prompt, hint, "Why?", "fixture")

    def test_only_prompt_and_closed_conditional_help_on_front(self):
        front = (ROOT / "anki/klose/expressions/anki/card_front.html").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r"{{(.*?)}}", front),
                         ["Prompt", "#PromptHint", "PromptHint", "/PromptHint"])
        section = front.split("{{#PromptHint}}")[1].split("{{/PromptHint}}")[0]
        self.assertRegex(section, r"(?s)<details\b[^>]*>.*?</summary>.*?{{PromptHint}}.*?</details>")
        self.assertNotRegex(front, r"<details\b[^>]*\bopen\b")
        self.assertNotIn("<details", front.replace(section, ""))
