"""Stage A shows vocabulary immediately and reserves translations for the answer."""
import csv
import json
from pathlib import Path
import re
import shutil
import subprocess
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

    @classmethod
    def setUpClass(cls):
        cls.base = ROOT / "anki/klose/expressions"
        cls.front = (cls.base / "anki/card_front.html").read_text(encoding="utf-8")
        cls.back = (cls.base / "anki/card_back.html").read_text(encoding="utf-8")

    def test_front_has_no_controls_or_answer_fields(self):
        self.assertEqual(re.findall(r"{{(.*?)}}", self.front),
                         ["Prompt", "#PromptHint", "PromptHint", "/PromptHint"])
        self.assertNotRegex(self.front, r"(?i)<(?:details|summary|button|input|a)\b|\bonclick\s*=")
        # Keep mixed hints hidden until the front has extracted just the vocabulary.
        self.assertRegex(self.front, r'<div\b[^>]*\bhidden[^>]*>{{PromptHint}}</div>')

    def test_back_preserves_answer_audio_and_lesson(self):
        fields = re.findall(r"{{([^#/].*?)}}", self.back)
        self.assertEqual(fields, ["FrontSide", "Target", "tts en_US:Target", "PromptHint",
                                  "Pattern", "MeaningUsage", "Examples"])

    @unittest.skipUnless(shutil.which("node"), "Node.js needed for template script simulation")
    def test_actual_template_scripts_on_published_cards(self):
        with (self.base / "publish/study.csv").open(encoding="utf-8-sig", newline="") as handle:
            cards = [[r["ExpressionID"], r["Prompt"], r["PromptHint"]] for r in csv.DictReader(handle)]
        scripts = re.findall(r"<script>(.*?)</script>", self.front + self.back, re.S)
        # Only the template scripts are code. All field values travel as JSON on stdin.
        simulation = r"""
const assert = require('assert').strict;
const rows = JSON.parse(require('fs').readFileSync(0, 'utf8'));
function field(textContent, hidden = false) {
  return {textContent, hidden, remove() { this.hidden = true; }};
}
for (const [id, text, help] of rows) {
  const prompt = field(text), speaker = field('', true);
  const words = field(help, true), translation = field(help);
  const front = {querySelector: key => ({
    '.prompt': prompt, '.function-label': speaker, '.prompt-hint[hidden]': help ? words : null
  })[key]};
  const document = {getElementById: key => ({
    'expression-front': front, 'dialogue-meaning': help ? translation : null
  })[key]};
  // The examples formatter is unrelated and safely skips a missing examples node.
  """ + "\n".join(scripts) + r"""
  const visible = field => field.hidden ? '' : field.textContent;
  const end = text.startsWith('对方说：“') ? text.indexOf('”　') : -1;
  const [meaning, terms] = help.split('词语：');
  assert.equal(visible(prompt), end < 0 ? text : text.slice(end + 2), id);
  assert.equal(visible(speaker), end < 0 ? '' : text.slice('对方说：“'.length, end), id);
  assert.equal(visible(words), terms ? terms.split('　').join('\n') : '', id);
  assert.equal(visible(translation), meaning.trim(), id);
}
"""
        subprocess.run(["node", "-e", simulation], input=json.dumps(cards), text=True, check=True)
