# Expressions 中文提示更新

2026 年 12 月 21 日。以 [2e2ac26](https://github.com/whisper-wind17/English/commit/2e2ac26033aa4b25b334f6f7e15ae99d41830781) 为基线。按 ExpressionID 对齐家长选定的新版提示，核对旧提示和英文目标后，逐条采用 176 条中文场景及 68 句对话。第一次发布改写了中文题面，随后根据家长意见简化翻面前的操作。

## 关键词怎么取舍

有些词容易让孩子卡住，跟这张卡要练的句型又没关系，可以在场景下方直接给出。问到西安之行，卡片给出兵马俑的英文名，仍需要自己组织过去时。比较脚的大小时，旧提示直接提供了 Your feet、bigger 和 mine，新版只给试穿鞋的场景。

附件中的 39 张词语卡保留 37 张。KE000132 去掉固定问法里的 feel，KE000155 去掉 big。另将 KE000069 的 festival 释为「节日」，艺术节由场景交代。KE000173 的 Internet 单独列词，不另加冠词。

## 当前版

正面没有按钮。孩子看到场景就可以开口。接话时，英文原话单独占一行，下面是中文任务。词语用小字显示。翻面先看参考回答，再核对对方说了什么。

| 张数 | 正面 | 翻面后补充的对话释义 | 抽查 |
| ---: | --- | --- | --- |
| 77 | 只有场景 | 无 | KE000155 不提示比较级和物主代词 |
| 62 | 对方原话、场景 | 有 | KE000091 回应喝果汁的邀请 |
| 31 | 场景、词语 | 无 | KE000004 直接显示悉尼的英文名 |
| 6 | 对方原话、场景、词语 | 有 | KE000124 直接显示兵马俑的英文名，问题的中文意思留到背面 |

同一列 PromptHint 中有 68 条释义、37 张卡的词语，6 张兼有两者，共 99 条非空。字段和内容沿用[首版中文题面](https://github.com/whisper-wind17/English/pull/32)，只更换[正面](../anki/klose/expressions/anki/card_front.html)和[背面](../anki/klose/expressions/anki/card_back.html)模板。FunctionLabel 只供检索。

### 验证与设备状态

- 相对 [d77a40b](https://github.com/whisper-wind17/English/commit/d77a40bc127e2ffecd732c66e5abe845a2c3b5fc)，正式导入 CSV、样式、稳定身份、学习顺序、内容审核和 Vocabulary 全部不变。新[发布清单](../anki/klose/releases/current.json)只更新两个模板摘要和 release_id，后者为 `c23bf1ea90968426eb8eadc19efc33d8cf542812eadefcdf03d32573faba3d97`。
- 替换模板后，旧清单未通过只读验证。完整重建、重复构建、只读验证和 56 项测试随后通过。用 Node.js 模拟实际脚本并从正式 CSV 逐张反查，覆盖多组词分行、翻面后保留正面、译文和词语分开、没有帮助信息时不显示空栏。
- 设备尚未操作。已导入首版中文场景时只需在原类型更新两个模板。仍使用 9 月版时，还需原地导入 [Expressions CSV](../anki/klose/expressions/publish/anki-import.csv)。详见[导入流程](ANKI_CURRENT_RELEASE_IMPORT.md)。实际显示、同步和学习效果等待家长反馈。

## 首版中文题面记录

首版把原先 138 张常显英文提示改为折叠查看。此交互已由上面的版本取代。

- 仅在[上游呈现](../anki/klose/expressions/learner/current.csv)改 Prompt、PromptHint，通过流水线重建发布文件。对比旧版正式 CSV，12 列中的其余 10 列逐行一致，176 个 ID 和顺序不变。Vocabulary 的清单、文件摘要和模板均未变化。
- 改动后 176 条均回到 pending，验证发布被阻断。逐项比对原意、说话人、参考表达及提示范围，追加[模型审校凭据](../anki/klose/expressions/learner/review_approvals/child-prompts-20261221.csv)。只为新版本记录模型审校，保留原人工及模型凭据。
- 完整构建、重复构建和只读验证通过，54 项测试通过。用发布数据逐张核对模板替换、静态折叠状态及模拟脚本执行结果。新增回归覆盖旧式提示、释义缺失、格式错误、泄露完整答案和默认展开等问题。语义和表达是否自然仍需逐条判断。
- [首版发布清单](https://github.com/whisper-wind17/English/blob/d77a40bc127e2ffecd732c66e5abe845a2c3b5fc/anki/klose/releases/current.json)的 release_id 为 `ecd975478d4b96b1f5aeca2a603386b2b39e9f607c5781d5674d12b73dd6a65e`。Expressions CSV 的 SHA-256 为 `a889d284f76af3bd0c4f5f12d8ceb175ccad8d4eb8000178540565cb9e43f583`。
