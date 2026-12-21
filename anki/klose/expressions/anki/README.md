# Klose Expression — Anki Note / Card Contract

本目录冻结 Klose Expressions 的长期 Anki 交互契约。Vocabulary 与 Expressions 使用独立 Note Type。

## Note Type / Deck

```text
Note Type = Klose Expression
Deck      = Klose-English::Expressions
Card Type = Production
```

长期保持 `1 Expression Note = 1 Card`。

## Note fields

字段顺序建议：

```text
ExpressionID
FunctionLabel
Prompt
PromptHint
Target
Pattern
MeaningUsage
Examples
LearnerLevel
LearningOrder
Sources
SourceBooks
```

`ExpressionID` 必须为第一字段，并长期稳定。

`Prompt` / `PromptHint` 使用语言中性字段名；不要改成 `ChinesePrompt`，因为 Front 语言会随 Learner Presentation 演进。

`LearningOrder` 是 curriculum/admission metadata，固定使用 6 位零填充字符串；它不属于 Identity，也不进入 Presentation fingerprint。

## Production contract

训练方向固定为：

```text
communicative intent / situation
→ active English production
```

[正面](card_front.html)只保留练习内容。接话时先显示对方的英文原话，再显示中文场景。有关键词时，在场景下方用小一号的字直接列出，多组词语各占一行。没有关键词时不留空行。去掉固定标题和所有提示按钮，`FunctionLabel` 只供分类与检索。

[背面](card_back.html)先显示参考回答，保留目标句发音。只有接话卡在回答下方显示对方原话的中文意思。

正面不得显示 `Target`、`Pattern`、`MeaningUsage` 或 TTS，避免在主动回忆前泄露答案。

答案面显示：

```text
FrontSide
Target
Target TTS
对方原话的中文意思（有对话时）
Pattern
MeaningUsage
Examples
```

TTS 使用：

```html
{{tts en_US:Target}}
```

Examples 默认不自动播放。

## Front language policy

当前使用 Stage A。写一两句日常中文，让孩子听一遍就知道该跟谁说什么。孩子主动开口时直接讲情境，接话时保留对方的原话。只提示与目标句型无关、可能难住孩子的词。不要给出整句答案、目标句型或语法标签。

正式 CSV 仍为 12 列，`#html:false`。以下为文本格式。表中的「空」代表字段留空。对话与任务、释义与词语、多组词语之间分别用一个全角空格（U+3000）隔开。

| 情况 | Prompt | PromptHint |
| --- | --- | --- |
| 直接说 | 你没戴表。问问同学现在几点了。 | 空 |
| 正面有词语 | 朋友正在悉尼。打电话问问他，那边天气怎么样。 | 词语：悉尼 · Sydney |
| 背面有释义 | 对方说：“Would you like some juice?”　你正好想喝杯果汁。怎么回答才有礼貌？ | 对方说的是“你想喝点果汁吗？” |
| 正面有词语，背面有释义 | 对方说：“What did you do in Xi'an?”　你们专门去看了兵马俑。给朋友讲讲。 | 对方说的是“你们在西安做了什么？”　词语：兵马俑 · the Terracotta Warriors |

正面脚本从 `PromptHint` 里只取「词语：」后面的部分，背面只取「对方说的是」开头的中文释义。原字段在正面先隐藏，避免闪现译文。脚本不执行时，正面保留完整题目，词语和释义可在背面查看。

CSV 不会安装模板。在原有 Note Type 中同时更新正反面，保留原样式。详见[导入说明](../../../../docs/ANKI_CURRENT_RELEASE_IMPORT.md)。

长期演进：

```text
Stage A — 中文短场景，接话时给对方原话，必要词语直接显示，对话释义放在背面
Stage B — concise English intent + English cue
Stage C — English-only situation / context
```

迁移到下一阶段不按固定年龄或年级自动发生；以真实学习表现为依据。当英文 Front 不再显著增加无关阅读负担时，才调整 Learner Presentation。

Front 语言变化只修改 `Prompt / PromptHint` 等 Presentation 字段：

```text
ExpressionID 不变
CanonicalForm 不变
FSRS / Review History 不重建
Presentation fingerprint 更新并重新 review / approve
```

## Card-back micro-lesson

答案面同时支持两种情况：

```text
已学表达 → retrieval / consolidation
第一次见到的简单表达 → lightweight acquisition
```

因此 Back 保留最小 micro-lesson：

```text
Target
Pattern
简短 Meaning / Usage
1–2 个替换 Examples
TTS
```

不把卡片扩展为完整语法课。

## Presentation fingerprint v1

`expression-presentation-v1` 依次连接以下 UTF-8 字段，字段之间使用 ASCII Unit Separator `0x1F`，再计算 SHA-256：

```text
LearnerProfile
LearnerLevel
ExpressionID
Prompt
PromptHint
Target
Pattern
MeaningUsage
Examples
FunctionLabel
ContextNote
```

这些字段任一变化，旧 approval 失效。`LearningOrder` 不进入 fingerprint。

## First formal card

```text
ExpressionID  = KE000001
Function      = 询问职业
Pattern       = What's [person]'s job?
LearningOrder = 000001
```

Front：

```text
小明刚聊到他妈妈。问问小明，他妈妈做什么工作。
```

Target：

```text
What's your mother's job?
```

## Historical first full import operational baseline

本节记录历史首次导入；当前计数及更新流程见 `../../../../docs/ANKI_CURRENT_RELEASE_IMPORT.md` 与 `../../releases/current.json`。

2026-09-06 用户已在 Anki Desktop 完成首次正式导入、排序、Deck Options 配置与同步。

已确认：

```text
Notes / Cards         = 66 / 66
LearningOrder         = 000001..000066
New #                 = 1..66, materialized only while cards were is:new
Preset                = Klose Expressions
New cards/day         = 2
Maximum reviews/day   = 9999
Learning steps        = 1m 10m
New card gather order = Ascending position
New card sort order   = Order gathered
New/review order      = Show after reviews
FSRS                  = ON
Desired retention     = 90%
FSRS parameters       = Default parameters
FSRS search scope     = deck:"Klose-English::Expressions" -is:suspended
Reschedule on change  = OFF
Sync                  = completed
```

这部分只记录首次运行时用户确认的 operational baseline。FSRS memory state / Due / Interval / Review History / Card State 仍以 Anki 为唯一真源；repo 不回写或重建这些状态。

后续只有尚未进入真实 Learning / Review 的 `is:new` Cards 才允许按 LearningOrder 初始化或调整 New #。一旦进入真实复习，不使用 repo 顺序重建其调度状态。
