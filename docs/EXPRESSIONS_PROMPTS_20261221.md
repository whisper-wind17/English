# Expressions 中文提示更新

2026 年 12 月 21 日。以 [2e2ac26](https://github.com/whisper-wind17/English/commit/2e2ac26033aa4b25b334f6f7e15ae99d41830781) 为基线。按 ExpressionID 对齐家长选定的新版提示，核对旧提示和英文目标后，逐条采用 176 条中文场景及 68 句对话。首版改写了中文题面，第二版取消正面提示按钮，第三版补全说话人和开口任务。

## 关键词怎么取舍

有些词容易让孩子卡住，跟这张卡要练的句型又没关系，可以在场景下方直接给出。问到西安之行，卡片给出兵马俑的英文名，孩子仍要自己想出动作和过去时的说法。比较脚的大小时，旧提示直接提供了 Your feet、bigger 和 mine，新版只给试穿鞋的场景。

附件中的 39 张词语卡保留 37 张。KE000132 去掉固定问法里的 feel，KE000155 去掉 big。另将 KE000069 的 festival 释为「节日」，艺术节由场景交代。KE000173 的 Internet 单独列词，不另加冠词。

## 当前版 · 先说清楚谁在跟谁说话

上一版接话卡只把英文原话放在最上面，孩子需要自己推断谁在问、自己代表谁回答。新版把中文场景放在最前面。68 张接话卡保留具体说话人，在英文原话下方用「轮到你了」标出孩子的任务。108 张主动开口的卡直接把场景和任务分成两行。所有提示都无需点击。

### KE000124

你和家人刚从西安回来。

**朋友问你**

“What did you do in Xi'an?”

**轮到你了**

告诉朋友，你们一家去看了兵马俑。

兵马俑 · the Terracotta Warriors

### 审校与验证

- 先只看中文，检查谁在说、跟谁说、要说什么。再对照英文核对说话人的身份、回答时的人称和具体内容。KE000030 和 KE000031 分开接电话与打电话的角色。KE000125 和 KE000162 同样听到朋友说去了动物园，前者要追问还做了什么，后者只问有没有做别的事。
- 相对 [#33](https://github.com/whisper-wind17/English/pull/33)，176 条正式 CSV 只改了 Prompt。英文原话、关键词、对话释义、答案、身份、学习顺序和准入不变。模板只改正面。历史审核凭据保留，新版另附[模型审校记录](../anki/klose/expressions/learner/review_approvals/scene-and-speaker-20261221.csv)。
- 题面变化后，176 条旧审核失效，未审版本被阻止发布。重新审校后，完整流水线、重复构建、只读验证和 57 项回归通过。逐张模拟正反面，核对没有漏掉角色、混入对话译文或重复提示。格式检查能拦截空场景、缺少说话人和空任务，语义是否清楚仍需结合孩子的实际使用判断。
- [发布清单](../anki/klose/releases/current.json)的 release_id 为 `c3872056c16bd6d0206110b6012d9bff9d028b2d8e4487cdbac3b01b90831f81`。正式 CSV 的 SHA-256 为 `f7c5cd6b15abf42b89e703e56823275032c585205284dcbc6208ca994196680c`。
- 已使用 #33 的设备需更新[正面模板](../anki/klose/expressions/anki/card_front.html)和 [CSV](../anki/klose/expressions/publish/anki-import.csv)。更早的版本还需更新[背面](../anki/klose/expressions/anki/card_back.html)。操作见[导入说明](ANKI_CURRENT_RELEASE_IMPORT.md)。设备未操作，学习效果等家长反馈。

## 第二版记录 · 取消正面提示按钮

正面没有按钮。孩子看到场景就可以开口。接话时，英文原话单独占一行，下面是中文任务。词语用小字显示。翻面先看参考回答，再核对对方说了什么。

| 张数 | 正面 | 翻面后补充的对话释义 | 抽查 |
| ---: | --- | --- | --- |
| 77 | 只有场景 | 无 | KE000155 不提示比较级和物主代词 |
| 62 | 对方原话、场景 | 有 | KE000091 回应喝果汁的邀请 |
| 31 | 场景、词语 | 无 | KE000004 直接显示悉尼的英文名 |
| 6 | 对方原话、场景、词语 | 有 | KE000124 直接显示兵马俑的英文名，问题的中文意思留到背面 |

同一列 PromptHint 中有 68 条释义、37 张卡的词语，6 张兼有两者，共 99 条非空。字段和内容沿用[首版中文题面](https://github.com/whisper-wind17/English/pull/32)，只更换[正面](../anki/klose/expressions/anki/card_front.html)和[背面](../anki/klose/expressions/anki/card_back.html)模板。FunctionLabel 只供检索。

### 验证与设备状态

- 相对 [d77a40b](https://github.com/whisper-wind17/English/commit/d77a40bc127e2ffecd732c66e5abe845a2c3b5fc)，正式导入 CSV、样式、稳定身份、学习顺序、内容审核和 Vocabulary 全部不变。[第二版清单](https://github.com/whisper-wind17/English/blob/51846858d8ab5425b35cf39fc62b81d4ac1ba861/anki/klose/releases/current.json)只更新两个模板摘要和 release_id，后者为 `c23bf1ea90968426eb8eadc19efc33d8cf542812eadefcdf03d32573faba3d97`。
- 替换模板后，旧清单未通过只读验证。完整重建、重复构建、只读验证和 56 项测试随后通过。用 Node.js 模拟实际脚本并从正式 CSV 逐张反查，覆盖多组词分行、翻面后保留正面、译文和词语分开、没有帮助信息时不显示空栏。
- 当时的变更只涉及两个模板。第三版同时更新了题面数据，当前导入要求见上文。

## 首版中文题面记录

首版把原先 138 张常显英文提示改为折叠查看。此交互已由上面的版本取代。

- 仅在[上游呈现](../anki/klose/expressions/learner/current.csv)改 Prompt、PromptHint，通过流水线重建发布文件。对比旧版正式 CSV，12 列中的其余 10 列逐行一致，176 个 ID 和顺序不变。Vocabulary 的清单、文件摘要和模板均未变化。
- 改动后 176 条均回到 pending，验证发布被阻断。逐项比对原意、说话人、参考表达及提示范围，追加[模型审校凭据](../anki/klose/expressions/learner/review_approvals/child-prompts-20261221.csv)。只为新版本记录模型审校，保留原人工及模型凭据。
- 完整构建、重复构建和只读验证通过，54 项测试通过。用发布数据逐张核对模板替换、静态折叠状态及模拟脚本执行结果。新增回归覆盖旧式提示、释义缺失、格式错误、泄露完整答案和默认展开等问题。语义和表达是否自然仍需逐条判断。
- [首版发布清单](https://github.com/whisper-wind17/English/blob/d77a40bc127e2ffecd732c66e5abe845a2c3b5fc/anki/klose/releases/current.json)的 release_id 为 `ecd975478d4b96b1f5aeca2a603386b2b39e9f607c5781d5674d12b73dd6a65e`。Expressions CSV 的 SHA-256 为 `a889d284f76af3bd0c4f5f12d8ceb175ccad8d4eb8000178540565cb9e43f583`。
