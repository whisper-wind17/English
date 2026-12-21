# Expressions 中文提示更新

2026 年 12 月 21 日。以 [2e2ac26](https://github.com/whisper-wind17/English/commit/2e2ac26033aa4b25b334f6f7e15ae99d41830781) 为基线。按 ExpressionID 对齐家长选定的新版提示，核对旧提示和英文目标后，逐条采用 176 条中文场景及 68 句对话。仅修改孩子开口前看到的内容。

## 关键词怎么取舍

有些词容易让孩子卡住，跟这张卡要练的句型又没关系，可以把它们放在折叠提示里。问到西安之行，孩子可以查兵马俑的英文名，仍需要自己组织过去时。比较脚的大小时，旧提示直接提供了 Your feet、bigger 和 mine，新版只给试穿鞋的场景。

附件中的 39 张词语卡保留 37 张。KE000132 去掉固定问法里的 feel，KE000155 去掉 big。另将 KE000069 的 festival 释为「节日」，艺术节由场景交代。KE000173 的 Internet 单独列词，不另加冠词。

| 正面可选帮助 | 张数 | 抽查 |
| --- | ---: | --- |
| 无 | 77 | KE000155 只给情境 |
| 只看对方说的是什么意思 | 62 | KE000091 回应喝果汁的邀请 |
| 只看关键词 | 31 | KE000004 可查 Sydney |
| 两种帮助独立展开 | 6 | KE000124 读懂对方的问题后，仍可自己回忆兵马俑的英文名 |

旧版 138 张直接显示英文提示。新版 99 张的 PromptHint 有内容，含对话释义，默认全部收起。原有 FunctionLabel 供检索。模板的脚本不执行时，释义与词语共用一个折叠按钮。

## 核对记录

- 仅在[上游呈现](../anki/klose/expressions/learner/current.csv)改 Prompt、PromptHint，通过流水线重建发布文件。对比旧版正式 CSV，12 列中的其余 10 列逐行一致，176 个 ID 和顺序不变。Vocabulary 的清单、文件摘要和模板均未变化。
- 改动后 176 条均回到 pending，验证发布被阻断。逐项比对原意、说话人、参考表达及提示范围，追加[模型审校凭据](../anki/klose/expressions/learner/review_approvals/child-prompts-20261221.csv)。只为新版本记录模型审校，保留原人工及模型凭据。
- 完整构建、重复构建和只读验证通过，54 项测试通过。用发布数据逐张核对模板替换、静态折叠状态及模拟脚本执行结果。新增回归覆盖旧式提示、释义缺失、格式错误、泄露完整答案和默认展开等问题。语义和表达是否自然仍需逐条判断。
- [本次发布清单](../anki/klose/releases/current.json)的 release_id 为 `ecd975478d4b96b1f5aeca2a603386b2b39e9f607c5781d5674d12b73dd6a65e`。Expressions CSV 的 SHA-256 为 `a889d284f76af3bd0c4f5f12d8ceb175ccad8d4eb8000178540565cb9e43f583`。

## 设备状态

未操作 Anki。桌面端需在原类型上更新[正面模板](../anki/klose/expressions/anki/card_front.html)并导入 [Expressions CSV](../anki/klose/expressions/publish/anki-import.csv)。背面和样式不变。按[导入流程](ANKI_CURRENT_RELEASE_IMPORT.md)核对卡片身份、复习记录与同步。设备实测及学习反馈等待家长输入。
