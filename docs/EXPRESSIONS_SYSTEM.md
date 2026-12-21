# Klose Expressions System

本文定义 Klose 从小学延续到高中、大学的长期 Expressions 学习系统。目标不是保存教材句子，而是把高价值英语表达稳定转化为可主动调用的语言能力。

动态状态见[英语进度](../anki/klose/NEXT.md)和[发布清单](../anki/klose/releases/current.json)。真实 pilot 观察见 [学习反馈](LEARNING_FEEDBACK.md)。

日常维护以 `expressions/learner/current.csv` 为持久呈现输入，统一运行 `klose_pipeline.py`；内容变更先失效为 pending，再由独立审核 CSV 显式批准。日常 CI 不重跑一次性 materialize/refine，也不自动审批。历史 identity、审核凭据受 Git 基线保护；详见 [变更流程](CHANGE_WORKFLOW.md)。

---

## 1. Learning objective

Vocabulary 与 Expressions 是不同 Learning Object：

```text
Vocabulary  = word / phrase / target sense
Expressions = communicative production unit
```

Expression 的学习目标不是“看到英文能理解”，而是：

```text
communicative intent / situation
→ actively produce appropriate English
```

Anki Expressions 可以同时承担两种作用：

```text
已有输入后的 retrieval / consolidation
+ 简单新表达的 lightweight acquisition
```

Meaningful Input / Interaction 仍是主要 acquisition 路径，但不作为 Learning Admission 的硬前置条件。若一个新表达能够通过卡片背面的简短 micro-lesson 清楚解释其含义、结构和用法，也可以直接进入学习。

典型路径可以是：

```text
Meaningful Input / Interaction
→ understand / notice expression
→ Anki retrieval + spacing
→ real speaking / writing reuse
```

也可以是：

```text
first encounter in Anki
→ Back micro-lesson: Target + Pattern + concise explanation + examples
→ Again / subsequent repetitions
→ active retrieval + spacing
→ real speaking / writing reuse
```

不为“首次见过”单独建立状态，也不区分第一次 Again 与遗忘后的 Again。`Again` 统一表示：当前还不能稳定主动产出该 Expression。

---

## 2. Long-term architecture

正式链路：

```text
Source Evidence / Learner Need
→ Expression Occurrence
→ Candidate Extraction
→ Expression Identity Resolution
→ Stable ExpressionID
→ Learner Presentation
→ Learning Admission + LearningOrder
→ Review / Approval
→ Release Registry
→ generated study.csv
→ generated anki-import.csv
→ Expression Release Gate
→ Anki
→ FSRS / Review History / Card State
→ Real-learning Feedback
```

小学阶段 Source 主要来自实际教材；以后可扩展到：

```text
Textbook
Reading / Listening
Teacher correction
Klose speaking / writing errors
Exam material
Authentic English content
Curated academic expressions
```

系统入口因此定义为 `Source Evidence / Learner Need`，而不是只绑定 textbook Useful Expressions。

---

## 3. Source Occurrence ≠ Expression Identity

教材原句属于 Source Fact，必须完整保存，但：

```text
一条教材原句 ≠ 一张 Anki Card
```

多个 Source Occurrence 可以映射到同一 Expression Identity。例如：

```text
She's a doctor.
Our neighbour is a firefighter.
→ [Person] is a/an [job].

We can do some chores.
We can go to the library.
→ We can [verb phrase].
```

反过来，一条较长原句也可能包含多个值得长期学习的 production units，因此逻辑关系允许：

```text
Occurrence 0..N ↔ 0..N ExpressionID
```

Pattern / slot 相似只用于 candidate matching；不能仅靠字符串或模板相似自动 merge。

---

## 4. Stable Expression Identity

Expression 使用独立长期主键：

```text
KE000001
KE000002
...
```

一个 Expression Identity 表示：

> 在一个明确 communicative function 下，值得长期主动调用的 canonical English realization。

最小 Identity：

```text
ExpressionID
CanonicalForm
FunctionKey
ExpressionType
SlotSchema
Status
CreatedFromOccurrence
```

Identity 判断不能只看 surface form。核心依据是：

```text
CanonicalForm + CommunicativeFunction
```

例如：

```text
KE000001
FunctionKey: ask_job
CanonicalForm: What's [person]'s job?
ExpressionType: slot_frame

KE000002
FunctionKey: request_permission
CanonicalForm: Can I [verb phrase]?
ExpressionType: slot_frame
```

ExpressionType 长期只保留必要分类：

```text
fixed
slot_frame
discourse_frame
```

spoken / written / formal / informal / academic 等属于 metadata，不制造新的 Identity 类型体系。

Stable ExpressionID 与 Vocabulary NoteID 同样受长期稳定性约束：普通内容修正、来源增加、教材升级、排序变化不得重编号或复用 ID；split / merge 必须显式 migration。

---

## 5. Vocabulary boundary

判断归属以 learning objective 为准。

例如：

```text
take part in
be responsible for
```

若训练目标是理解并记住词义/搭配，属于 Vocabulary。

```text
Would you mind [doing ...]?
One possible reason is that [clause].
```

若训练目标是面对交际意图时主动产出，属于 Expressions。

不得为了方便把完整 communicative pattern 塞进 Vocabulary，破坏 Vocabulary 的 `1 Note = 1 target sense`。

---

## 6. Learner Presentation

Stable ExpressionID 可以长期不变；Klose 在不同年龄阶段如何学习它，可以变化。

Presentation 至少包含：

```text
LearnerProfile
LearnerLevel
ExpressionID
Prompt
PromptHint
Target
Pattern
FunctionLabel
ContextNote
```

字段保持语言中性，不使用 `ChinesePrompt` 这类硬编码命名，因为同一个 Expression 的 Front 语言会随学习能力演进。

### Front language evolution policy

长期方向不是永久使用中文，也不是现在就强制全英文，而是逐步降低母语支撑：

```text
Stage A — current elementary phase
先给中文场景，标明谁说了哪句英文，再交代孩子要说什么
→ English production

Stage B — transition phase
简短英文 intent + 英文 slot cue
→ English production

Stage C — advanced phase
纯英文 situation / context
→ English production
```

当前使用 Stage A。每张卡交代孩子在和谁说话、发生了什么、轮到自己该做什么。用孩子平常听得懂的话。可以直接说清时间、地点或人物，不必为避开翻译而把意思写成抽象的任务说明。

- 孩子先开口时，把眼前的情景和要做的事分开写。例如「你忘了戴表。」接着是「问问同学现在几点了。」
- 有人先开口时，先说明谁在做什么，再写明说话人和英文原话。最后用「轮到你了」引出孩子的任务。西安一题先说「你和家人刚从西安回来」，接着标明是朋友在问 “What did you do in Xi'an?”，最后让孩子告诉朋友，一家人去看了兵马俑。
- 审校时先遮住英文和背面，只读中文。看能否说清在跟谁说话、自己是哪个角色、接下来要回答什么或问什么。代词要有明确的人物可以指，扮演别人时要先说清身份。再对照英文检查人称、时间和问答方向。
- 某个词可能难住孩子，且它不属于这张卡要练的说法，才在场景下方用小字列出。例如练过去时可以提示兵马俑的英文名，动作和时态由孩子自己说。练比较时不提前给 bigger 和 mine。

同一情境可能有多种地道说法。交流时看对方能否听懂、意思是否合适。若孩子用了另一种说法，单独看这次有没有练到目标句型。不要据此推断孩子已经掌握或遗忘。实际学习观察等家长输入。

Front 向英文迁移不按固定年级或年龄自动触发，也不需要新增 acquisition-history 状态。应根据真实学习表现决定：当 Klose 能稳定理解简短英文 intent，且英文 Front 不再显著增加无关阅读负担时，可以把 Presentation 从 Stage A 调整到 Stage B；以后再进入 Stage C。

这种变化只属于 Learner Presentation：

```text
ExpressionID 不变
CanonicalForm 不变
已有 Anki FSRS / Review History 不变
Prompt / PromptHint 可更新
Presentation fingerprint 变化 → 重新 review / approve
```

例如同一个 Expression：

```text
KE000001
CanonicalForm: What's [person]'s job?
```

当前：

```text
Prompt: 你和小明在聊爸妈的工作。　问问小明，他妈妈是做什么的。
PromptHint: （留空）
Target: What's your mother's job?
```

以后可以变成：

```text
Prompt: Your friend is talking about his mum. Ask about her job.
PromptHint: （留空）
Target: What's your mother's job?
```

再往后可以使用更自然的纯英文 situation，而无需建立新的 ExpressionID。

Presentation fingerprint 应覆盖当前发布可见学习内容，例如：

```text
Prompt
PromptHint
Target
Pattern
FunctionLabel
ContextNote
LearnerLevel
```

这些字段变化后旧 approval 失效；`LearningOrder` 不进入内容 fingerprint。

---

## 7. Learning Admission

Source Grade、LearnerLevel、Learning Admission 必须继续分离。

一个 Candidate 不因为出现在教材 Useful Expressions 中就自动进入 Anki。

正式 admission 至少要求：

```text
communicative function clear
high transfer value
appropriate for current LearnerLevel
worth active production practice
presentation reviewed
```

对于 Klose 尚未接触过的新表达，还需要满足：

```text
meaning / usage can be taught clearly by a compact card-back micro-lesson
```

复杂语法、高度依赖上下文、无法靠短解释理解的表达，不适合用 Anki 作为第一次 acquisition，应先通过教材、阅读、听力、对话或单独讲解建立理解。

低迁移、强上下文依赖、一次性叙述句应保留为 Source Fact，但可以永久 held。

LearningOrder 是 repo 中 curriculum/admission 状态；FSRS / Due / Interval / Review History / Card State 仍以 Anki 为真源。

---

## 8. Anki contract direction

长期 Deck / Note Type：

```text
Deck:      Klose-English::Expressions
Note Type: Klose Expression
```

不按年级建立 Deck。小学、高中、大学 Expressions 共用长期 Identity 与 Deck；来源和学习阶段通过 metadata / tags / admission 管理。

主 Card 训练方向固定为：

```text
Intent / Situation
→ English Production
```

以 KE000001 为例，正面只显示场景和任务。

> 你和小明在聊爸妈的工作。　问问小明，他妈妈是做什么的。

Klose 主动说：

```text
What's your mother's job?
```

Back 至少应能同时支持首次理解与后续复习：

```text
What's your mother's job?

Pattern:
What's [person]'s job?

Meaning / Usage:
询问某人是做什么工作的。

Examples:
What's your father's job?
What's your uncle's job?

TTS
```

解释保持短小，只承担 micro-lesson，不把卡片做成完整语法课。

正面只显示本轮对话需要的信息。教学分类留在后台。读完题就可以开口，无需点击提示。提示和模板约定见[卡片说明](../anki/klose/expressions/anki/README.md)。

---

## 9. Physical layout

Expressions 使用独立 bounded context，不复用 Vocabulary 的 Registry / Review / Publish 文件：

```text
anki/klose/expressions/
├── master/
│   ├── expression_registry.csv
│   ├── expression_occurrences.csv
│   ├── source_expression_map.csv
│   └── release_registry.csv
├── learner/
│   ├── current.csv
│   ├── learning_admission.csv
│   └── presentation_review_registry.csv
├── review/
│   └── candidate_registry.csv
├── anki/
│   └── note_contract.md
└── publish/
    ├── study.csv
    └── anki-import.csv
```

实际教材证据继续保存在：

```text
anki/klose/source_reference/
```

Source / Candidate 不直接成为正式 KE Notes。

---

## 10. Release gate

Expressions 必须建立与 Vocabulary 独立但同等级别的 executable gate。至少验证：

- ExpressionID stable，无静默重编号/复用；
- Source Occurrence 可追溯；
- candidate → identity 决策无 unresolved blocker；
- released Expression 的 communicative function 明确；
- Learning Admission 显式；
- current Presentation fingerprint 已 review / approve；
- allowed LearningOrder 唯一、连续、格式稳定；
- held Expression 无 LearningOrder；
- `study.csv` 可由当前上游状态确定性生成；
- `anki-import.csv` 与 released/admitted set 一致；
- 已存在 Anki FSRS / Review History 不因 repo rebuild 被重建。

---

## 11. Real-learning feedback

系统优化必须主要依据真实学习，而不是为了 schema 完整性不断增加字段。

Expressions 重点观察：

```text
Again ratio
can produce without Chinese translation
slot substitution success
pattern over-generalization
speaking pronunciation / fluency
transfer to unseen situations
real speaking / writing reuse
actual daily review load
```

`Again` 不做 acquisition history 细分；无论是第一次见还是以前学过，当前阶段都只表示“这次还不能稳定主动产出”。

尤其要区分：

```text
memorized one sentence
vs
acquired reusable production pattern
```

如果 Klose 只能复现卡片原句、不能替换 slot 或迁移到新场景，应优先修改 Presentation / practice design，而不是增加更多相似卡。

Front 语言是否可以从 Stage A 向 Stage B / C 演进，也应依据真实学习表现判断，而不是为了形式上的“全英文”提前增加负担。

---

## 12. Current design decision

表达卡工程链已实现；学习效果采用小规模 one-month pilot，实际开始时间须由学习记录确认：

```text
freeze identity/release contract
→ resolve Grade-4 priority candidates
→ create reviewed learner presentations
→ build deterministic publish + release gate
→ create formal Anki Note Type / Deck
→ run real learning for one month
→ evaluate before scaling
```

当前 Front policy：

```text
Stage A = 中文场景，接话时写明说话人和原话，再给开口任务。必要词语直接显示，对话释义在背面
```

长期演进：

```text
Stage A
→ Stage B: concise English intent + English cue
→ Stage C: English-only situation / context
```

这一演进只修改 Learner Presentation，不修改 Stable ExpressionID，也不重建 Anki 学习历史。

批次见[英语学习进度](../anki/klose/NEXT.md)。LearningOrder 读取 Expressions 准入表，实际 New/day 和复习状态以 Anki 为准。学习效果等待家长提供观察记录。
