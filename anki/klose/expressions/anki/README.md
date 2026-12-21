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

[正面](card_front.html)先交代情景。遇到对话，先写明谁在说，再显示这个人的英文原话。接着显示「轮到你了」和孩子要说的内容。没有对话时直接从情景进入任务。需要的词语在下方用小字列出，每组一行。正面没有提示按钮，`FunctionLabel` 只供分类和检索。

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

当前使用 Stage A。先用日常中文交代发生了什么，明确孩子跟谁说话。接话时要写出说话人，避免只写「对方」或只放一句英文。最后说清要表达的意思。提问、回答、追问和向别人提建议是不同的任务。只给「你怎么回答？」会让孩子猜题。

正式 CSV 沿用 12 列和 `#html:false`。在 `Prompt` 中用全角空格（U+3000）分隔场景、可选的带说话人的英文原话、开口任务。英文原话用中文双引号引出。不要依赖上一张卡补足人物和背景。`PromptHint` 继续存对话释义和必要的词语，多项之间用同一分隔符。下表的「空」表示字段留空。

| 情况 | Prompt | PromptHint |
| --- | --- | --- |
| 主动询问 | 你忘了戴表。　问问同学现在几点了。 | 空 |
| 提问并提示地名 | 朋友在悉尼，你正跟他打电话。　问问他，悉尼那边天气怎么样。 | 词语：悉尼 · Sydney |
| 礼貌回应 | 你去同学家做客，同学拿来一瓶果汁。　同学问你：“Would you like some juice?”　你正好想喝一点。怎么礼貌地答应他？ | 对方说的是“你想喝点果汁吗？” |
| 回答并提示专名 | 你和家人刚从西安回来。　朋友问你：“What did you do in Xi'an?”　告诉朋友，你们一家去看了兵马俑。 | 对方说的是“你们在西安做了什么？”　词语：兵马俑 · the Terracotta Warriors |

正面脚本从 `PromptHint` 里只取「词语：」后面的部分，背面只取「对方说的是」开头的中文释义。原字段在正面先隐藏，避免闪现译文。脚本不执行时，正面保留完整题目，词语和释义可在背面查看。

CSV 不会安装模板。在原有 Note Type 中更新有变动的模板，保留原样式。详见[导入说明](../../../../docs/ANKI_CURRENT_RELEASE_IMPORT.md)。

长期演进：

```text
Stage A — 先给情景，接话时写明说话人和原话，再给开口任务。必要词语直接显示，对话释义在背面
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
你和小明在聊爸妈的工作。
问问小明，他妈妈是做什么的。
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
