# 英语学习进度

[英语规则](AGENTS.md) · [项目索引](../../NEXT.md) · [发布清单](releases/current.json) · [导入流程](../../docs/ANKI_CURRENT_RELEASE_IMPORT.md)

## 2026-12-21 Expressions 正反面

[更新记录](../../docs/EXPRESSIONS_PROMPTS_20261221.md)覆盖 176 张卡。正面无需点击。37 张直接显示关键词，68 张在背面提供对话释义，其中 6 张兼有两者。与同日的折叠提示版相比，CSV 和样式保持不变。完整重建、只读验证和 56 项测试通过。

- **Expressions 待更新**　9 月的桌面确认只适用于旧版。备份后按[导入流程](../../docs/ANKI_CURRENT_RELEASE_IMPORT.md)在原类型更新[正面模板](expressions/anki/card_front.html)与[背面模板](expressions/anki/card_back.html)。仍用 9 月题面时，还要按 ExpressionID 更新 [CSV](expressions/publish/anki-import.csv)。已导入同日新版 CSV 时无需重复导入。不重排。桌面更新、同步及 iPad 抽查均待确认。
- **Vocabulary**　正式 CSV 与模板未变，保留 11 月桌面确认，iPad 仍待确认。
- **学习效果**　等家长提供实际练习反馈。本次只做内容和程序复核，未调整 FSRS 或新增学习评价。

## 2026-12-20 工程整改

[本轮记录](../../docs/MAINTENANCE_20261220.md)涵盖新卡暂缓、只读校验、难度配置、工作流和设备记录。该次整改没有改变学习难度、教材、准入、导入内容或模板。本地完整重建、只读校验与 51 项测试通过。

- **设备**　Vocabulary 最近一次桌面导入和同步确认在 11 月 2 日。Expressions 当时沿用 9 月 12 日已确认的内容。两类卡片都缺少 iPad 同步与抽查确认，未取得设备本地文件摘要。[设备记录](releases/device_receipts.json)按卡组分别核对。
- **学习效果**　等待家长输入。保留现有观察状态，不推算成绩，不代填评价，不调整每日新卡量或 FSRS。

## 2026-11-02 新概念一全册

[全册任务](../../docs/NCE1_FULL_BOOK_RELEASE.md)记录 906 条教材出现记录和 889 个目标义项。前 150 条保留教材照片证据，其余 756 条保留原有参考级别及独立义项审核。模型审校不能视作家长确认或逐页教材核验。

课程先选四年级教材，再排新概念一、五六年级和第三方目标。相同义项沿用首次出现的位置。准入只控制尚未开始学习的卡片，已学卡调度归 Anki。

历史证据见[全册事务核对](review/nce1_reconciliation/full_book_transaction_validation.json)、[导入记录](../../docs/NCE1_FULL_BOOK_IMPORT.md)、[首批检查点](../../docs/archive/checkpoints/2026-11-02-before-nce1-full/NEXT.md)与[分域前记录](https://github.com/whisper-wind17/English/blob/f92df71b8012c43571e2f50d0a8fe0823318c3d5/NEXT.md)。
