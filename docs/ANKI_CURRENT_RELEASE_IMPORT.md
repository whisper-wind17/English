# 当前发布导入 Anki

使用 [current.json](../anki/klose/releases/current.json) 中同一 release_id 对应的正式包，先确认完整 Release Ready 通过。数量、allowed/held、最大 LearningOrder、PromptHint 数量和 SHA-256 均读取清单；本文不维护第二份当前计数。

| 对象 | 正式文件 | Note Type | 匹配字段 | Deck |
| --- | --- | --- | --- | --- |
| Vocabulary | anki/klose/publish/anki-import.csv | Klose Vocabulary | NoteID（第一字段） | Klose-English::Vocabulary |
| Expressions | anki/klose/expressions/publish/anki-import.csv | Klose Expression | ExpressionID（第一字段） | Klose-English::Expressions |

## 哪些卡组需要更新

运行 `python tools/klose_device_status.py`，分卡组查看最近一次设备确认。对照当前发布清单和[设备凭据](../anki/klose/releases/device_receipts.json)。以下比较均指仓库文件，不能代替设备本地校验。

| 情况 | 处理 |
| --- | --- |
| 已确认导入，CSV 和模板均未变化 | 沿用已确认的卡组，无需因另一个卡组更新而重复导入 |
| 仅 CSV 摘要变化 | 核对变化后更新对应卡组，即使笔记总数相同也要检查 |
| CSV 和模板同时变化 | 在原有 Note Type 中更新有变动的模板，再按稳定 ID 导入。只导入 CSV 不会更新模板 |
| 仅模板变化 | 在现有 Note Type 原地更新相应模板或样式，保留 Card 身份 |
| 没有对应凭据或设备本地状态不明 | 先核实版本、已有笔记和同步状态，不推断已完成 |

## 导入前


1. 备份 Collection，记录几张已有卡的 ID、Review History、Due/Interval 与 UserMemo。
2. 核对本地正式 CSV 的 SHA-256 与清单；当前待审为零。`study.csv` 只用于审计，不导入。
3. 使用已有 Note Type，Existing Notes = Update，Match scope = Note Type；不要创建第二套类型或删除重建 Cards。
4. 按 CSV `#columns` 映射字段。Vocabulary 最后一列 Tags → Anki Tags；UserMemo → Nothing / 不映射。Expressions 按其 12 列契约映射，UserMemo 同样不覆盖。

字段顺序和正反面行为以 [Vocabulary 卡片契约](../anki/klose/anki/README.md) 和 [Expressions 卡片契约](../anki/klose/expressions/anki/README.md) 为准。CSV 的 Tags 映射到 Anki 标签，不映射到本地 UserMemo。LearningOrder 按字段名核对，避免凭界面序号猜测。

## Expressions 场景与对话更新

本次更新了[正面模板](../anki/klose/expressions/anki/card_front.html)和 [Expressions CSV](../anki/klose/expressions/publish/anki-import.csv)。备份后在已有的 `Klose Expression` → `Production` 中替换 Front Template，按 ExpressionID 原地导入。保留原字段和样式，不重排。多个版本均为 176 张，需按清单摘要区分。

| 设备现有内容 | 需要更新 |
| --- | --- |
| 9 月旧版或 12 月 21 日折叠提示版 | 正面、[背面](../anki/klose/expressions/anki/card_back.html)和 CSV |
| 已使用 #33 版，关键词直接可见，背面有对话释义 | 正面和 CSV，背面不变 |
| 已核对 CSV 或模板与当前清单相同 | 只更新有变化的部分 |

在桌面和 iPad 上各抽查一次。KE000124 先显示「你和家人刚从西安回来」，再显示「朋友问你」和英文问句，接着是「轮到你了」及要告诉朋友的事。兵马俑的英文名直接可见，问题的中文意思留在背面。KE000030 是接电话的 Mark，KE000031 是打电话的 John。KE000155 只有情景和任务，没有多余的说话人或提示按钮。

## 导入和新卡准入

只导入需要更新的卡组，核对稳定 ID 集合和最终行数。新增数量取决于设备已有的 ID。

只对仍为 `is:new` 的卡物化准入：allowed 可以进入新增队列；held 保持 suspended。以当前 learning_admission.csv 的 ID 集合为准，不能把累计的旧 Tags 当作唯一依据，因为导入未必删除旧标签。

Vocabulary 的显式暂缓决策见 [admission_decisions.csv](../anki/klose/learner/admission_decisions.csv)。这些 NoteID 保留在发布包中供原地更新；若仍未学习，应暂停新增。若已经进入 Learning / Review，不因 repo hold 批量改 suspension、Due 或历史。

恢复准入前先确认卡片仍为 New 且当初只因课程规则而暂停。保留家长手动暂停的卡片。Expressions 的 held 项不进入当前 CSV，不能据此删除设备端旧笔记。

仅对 allowed、is:new、未 suspended 的卡按 LearningOrder 升序 Reposition：Start=1、Step=1、Randomize=OFF、Shift existing=ON。已有学习卡不参与，不为凑满清单中的 allowed 数量重排旧卡。

## 验收和同步

核对最终稳定 ID、Notes/Cards 数量、每 Note 一张卡、当前模板和字段。抽查同词不同义提示（如 cook、over、may/May）、sure 的回应请求例句、一般大小的 size；Expressions 抽查 KE000137 的建议提示和 KE000147 的地点句型。

再核对几张旧卡的 Review History、Due/Interval、Card identity 与 UserMemo 保留；出现重置则停止后续操作，排查匹配与类型，必要时从备份恢复。

Desktop 验收后同步至 AnkiWeb，再由 iPad 同步并抽查。每个卡组和设备分别记账。未确认的设备保持 pending，不根据其他设备、相同笔记数或整包 release_id 推断已完成。

[设备凭据](../anki/klose/releases/device_receipts.json) 采用追加记录。先在[英语进度](../anki/klose/NEXT.md)中记下实际确认，待该提交可引用后登记证据提交、日期及对应仓库 CSV 摘要。没有核对设备文件时，device_local_sha256 保持 null。仓库不保存设备截图、原始复习记录或私人笔记。

长期边界见 [Anki 同步契约](ANKI_SYNC_WORKFLOW.md)，实际学习观察见 [学习反馈](LEARNING_FEEDBACK.md)。

新记录在进度文档中单独占一行，格式为 `device-confirmed YYYY-MM-DD <卡组> <设备> <release_id>`。卡组取 `vocabulary` 或 `expressions`，设备取 `desktop` 或 `ipad`。仅在已核对本地 CSV 时，行末空一格追加该文件的 SHA-256。桌面端需已导入并同步，iPad 需已同步且抽查通过。分域前的三条历史记录按原提交、卡组及日期校验。
