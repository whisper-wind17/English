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
    def test_scene_and_task_with_optional_line_and_words(self):
        scene = "你和家人刚从西安回来。　"
        line = "朋友问你：“What did you do in Xi'an?”　"
        task = "告诉朋友，你们一家去看了兵马俑。"
        meaning = "对方说的是“你们在西安做了什么？”"
        words = "词语：兵马俑 · the Terracotta Warriors"
        for prompt, hint in [
            (scene + task, ""), (scene + task, words),
            (scene + line + task, meaning), (scene + line + task, meaning + "　" + words),
        ]:
            with self.subTest(hint=hint):
                check_front(prompt, hint, "We went to see the Terracotta Warriors.", "fixture")

    def test_reject_incomplete_scenes_and_unclear_roles(self):
        intro = "你和家人刚从西安回来。"
        line = "朋友问你：“What did you do in Xi'an?”"
        task = "告诉朋友，你们一家去看了兵马俑。"
        help_text = "对方说的是“你们在西安做了什么？”"
        for prompt, problem in [
            (line + "　" + task, "invalid scene"),
            (intro + "　" + line + "　", "missing scene or speaking task"),
            (intro + "　" + line + "　你怎么回答？", "unspecified speaking task"),
            (intro + "　" + line.split("：")[1] + "　" + task, "missing dialogue speaker"),
            (intro + "　对方说：“Hello!”　" + task, "missing dialogue speaker"),
            (intro + "　" + task, "translation without dialogue"),
        ]:
            with self.subTest(prompt=prompt), self.assertRaisesRegex(SystemExit, problem):
                check_front(prompt, help_text, "We went to see the Terracotta Warriors.", "fixture")

    def test_reject_legacy_cues_broken_help_and_revealed_answer(self):
        task = "朋友突然改变了主意。　问问朋友原因。"
        dialogue = "你和朋友在打电话。　朋友说：“Hello!”　跟朋友打声招呼。"
        for prompt, hint, problem in [
            (task, "person: your mother", "optional word"),
            (dialogue, "词语：朋友 · friend", "dialogue meaning"),
            (dialogue, "对方说的是“你好！” 词语：朋友 · friend", "dialogue meaning"),
            (task, "词语：谁 · who　词语：什么 · what", "optional word"),
            (task, "词语：为什么 · why", "full target"),
            ("你和朋友在聊天。　朋友问你：“Why?”　告诉他原因。", "对方说的是“为什么？”", "full target"),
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
        self.assertIn('hidden>轮到你了</div>', self.front)
        self.assertLess(self.front.index('class="scene '), self.front.index('class="speaker '))
        self.assertLess(self.front.index('class="speaker '), self.front.index('class="line '))
        self.assertLess(self.front.index('class="turn '), self.front.index('{{Prompt}}'))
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
  const prompt = field(text), scene = field('', true), turn = field('轮到你了', true);
  const speaker = field(''), line = field(''), dialogue = field('', true);
  const words = field(help, true), translation = field(help);
  const front = {querySelector: key => ({
    '.scene': scene, '.dialogue': dialogue, '.speaker': speaker, '.line': line, '.turn': turn,
    '.prompt': prompt, '.prompt-hint[hidden]': help ? words : null
  })[key]};
  const document = {getElementById: key => ({
    'expression-front': front, 'dialogue-meaning': help ? translation : null
  })[key]};
  // The examples formatter is unrelated and safely skips a missing examples node.
  """ + "\n".join(scripts) + r"""
  const visible = field => field.hidden ? '' : field.textContent;
  const parts = text.split('　');
  const [meaning, terms] = help.split('词语：');
  assert.equal(visible(scene), parts[0], id);
  assert.equal(visible(prompt), parts[parts.length - 1], id);
  assert.equal(dialogue.hidden, parts.length !== 3, id);
  assert.equal(visible(turn), parts.length === 3 ? '轮到你了' : '', id);
  if (!dialogue.hidden) {
    assert(visible(speaker).length > 0 && visible(line).length > 0, id);
    assert.equal(visible(speaker) + '：' + visible(line), parts[1], id);
  }
  assert.equal(visible(words), terms ? terms.split('　').join('\n') : '', id);
  assert.equal(visible(translation), meaning.trim(), id);
}
"""
        subprocess.run(["node", "-e", simulation], input=json.dumps(cards), text=True, check=True)
