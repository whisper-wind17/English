# 日常变更与发布

本地与 GitHub Actions 统一执行 `tools/klose_pipeline.py`。从仓库根目录运行，使用 Python 3.12 标准库和完整 Git 历史。

## 输入与状态

| 修改对象 | 持久输入 | 结果 |
| --- | --- | --- |
| 来源、教材版本 | source_reference / reconciliation / source registries | 核对来源后才能进入 Identity |
| 稳定身份 | note_registry / expression_registry、显式 migration | 新增可追加；既有身份受 Git 基线保护 |
| Vocabulary 题面、例句 | learner/prompt_hint_overrides.csv、presentation_adjustments.csv；第三方例句优先使用 content_corrections.csv | 重建后对应内容退回 pending |
| Vocabulary 新卡准入 | learner/admission_decisions.csv | allowed/held 按当前决策生成，不改稳定身份 |
| Expressions 呈现 | expressions/learner/current.csv | 日常 durable 输入；历史 materialize/refine 工具不在日常流水线 |
| Expressions 准入 | expressions/learner/learning_admission.csv | held 保留身份、清空顺序；allowed 顺序需重新连续排列 |
| 审核 | 各自 learner/review_approvals/ 的新批次 | 逐条核对后显式批准；既有凭据不可改写 |
| 学习证据 | feedback/ | 未观察不推断；困难支撑词进入发布 blocker |

`Vocabulary Master`、Vocabulary `learner/current.csv`、review 同步状态和 publish 由上游生成；不要手工修改发布 CSV 修结果。Expressions 的 `current.csv` 是当前人工/模型维护呈现，不在每日构建中重新套用历史生成模板。

## 执行

```bash
python tools/klose_pipeline.py build --baseline <本轮修改前的commit>
```

构建包括历史身份/发布/审批保护、全部 Vocabulary overlay、准入、题面、review 同步和 Expressions 构建。`build_valid=true` 允许存在待审内容。随后逐条审校发生变化的内容，使用 [显式审核流程](LEARNER_REVIEW_REGISTRY.md)。

```bash
python tools/klose_pipeline.py all --baseline <本轮修改前的commit> --report /tmp/klose-status.json
python -m unittest discover -s tests -v
```

## 命令的边界

| 命令 | 读写范围 | 通过条件 |
| --- | --- | --- |
| `build` | 写入派生内容，保留未审状态 | 身份、来源、当前配置与构建一致，仍可存在待审项 |
| `verify` | 在临时目录复制当前输入并重建，只读对比仓库。可将报告输出到仓库外 | 临时重建通过全部发布检查，所有派生文件、报告和清单与工作区逐字节一致 |
| `all` | 在工作区完整构建两次，生成清单 | 审核、准入、发布、历史保护和复建一致性均通过 |

`verify` 发现过期报告、未重建的模板摘要或清单漂移会失败，且不会修复原件。检查原因后用 `all` 生成正式结果。读取设备状态可单独运行 `python tools/klose_device_status.py`。凭据有效性与设备是否已完成同步分别判断。

PR 使用 base SHA，main push 使用 event.before，本地默认 HEAD^。本地有未提交变更时可显式传入修改前的提交。保留完整历史，缺失基线、历史事务或设备凭据所引用的提交时，先补齐再验证。

## 学习难度与新卡准入

[profile.json](../anki/klose/config/profile.json) 定义当前学习难度。课程段配置只描述来源与排序。五六年级范围声明、旧批次和审批凭据保留作出决定时的难度。升级时显式迁移当前学习范围、呈现、准入与审核。只改数字会触发一致性检查，不能用覆盖旧审批的方式消除冲突。

新概念全册覆盖与当前准入独立。暂缓时在 [admission_decisions.csv](../anki/klose/learner/admission_decisions.csv) 记录目标、身份指纹、理由、审核人类型和日期。重复义项另须指定仍准入的保留身份。恢复时撤销对应的暂缓决策或改为有效的准入决定，保留 Git 历史。不得删改来源和稳定身份。现有卡片是否已学、是否由家长手动暂停须在设备上核对。

## 自动化与并发

主流程保留 `Build Valid`、`Release Ready` 两个检查，PR 和手动运行只有读取权限。仅涉及视频、根目录进度、首页或说明文档时执行便携测试。英语、共享规则、工作流和测试变化时执行完整构建与回归。人教版基础教材构建生成候选文件，审核后以正常变更合入。

只有通过前两项检查的 main push 可以启动 `Publish validated outputs`。它从干净检出重新执行 `all --persist`，检查 origin/main 仍是同一提交，且变更仅涉及允许的派生产物。并发时拒绝推送，基于新版重新构建。严禁把旧结果 rebase 到新的输入上。

分支保护单独由 GitHub 管理。若要求所有更新经 PR，请将 `all` 自动生成的派生产物随同上游变更一起提交，合并后发布任务会核对无差异。不要绕过保护或手工修补 CSV。

## Identity migration

Vocabulary 既有身份变更必须在 identity_migrations.csv 追加未用过的 MigrationID，包含 `NoteID, Status=approved, BaselineCommit, BeforeFingerprint, AfterFingerprint, Reason`；前后 fingerprint 由 `klose_git_history.identity_fingerprint` 对 `check_klose_persistent_state.IDENTITY_FIELDS` 计算。原有字段和历史行保留。

授权只匹配该基线和该次精确变化；同一个 ID 的旧批准不能给以后改义豁免。Expressions 当前直接阻止历史身份变化；若确需 split/merge，应先设计显式迁移及回归验证，不可删掉保护绕过。

## 完成标准

遵守 AGENTS 的 `IMPLEMENTED → VALIDATED → CHECKPOINTED`：最终代码状态完整重建、独立反向验证、状态转换与 diff 范围检查后，记录 NEXT 和对应任务文档。再重复重建一次，确认派生文件无漂移。提交代码不代表设备已导入，也不代表学习效果已验证。

已完成的一次性交易见[历史工作流](archive/workflows/)和[本轮归档](archive/workflows/klose-20261220/)。仅在隔离副本、对应历史版本上按需重放，不将旧脚本重新挂到 main 的日常变更。
