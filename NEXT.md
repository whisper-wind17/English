# NEXT — Klose Learning

## 2026-12-17 · 自然科普视频

先读[系列制作要求](video/SERIES.md)、[制作能力地图](video/README.md)和 [EP01 任务单](video/episodes/EP01-pearl/README.md)。全系列以 BBC 自然纪录片的叙事品质为标杆，面向 9～12 岁儿童。EP01《珍珠是如何生成的？》v007 已由 Kevin 审稿通过。15 段、1,200 个汉字、计划 8 分 35 秒。个人文件库中 `EP01-Pearl-v007-final.md`、定稿 PDF 和同版无声分镜预演（MP4、HTML）已完成。**两次付费合成均已完成。** 01–08 和 09–15 各一次，合计 299.84 秒，回执报告 2,544 个计费字符。授权已用完。后续剪辑复用原声，勿重跑配音入口。

**指尖摸索已单独重做，Touch02 待 Kevin 审看。** Motion01 首段动画感太强。打开 `D:\KloseVideo\Projects\EP01-pearl\v007\motion02\Touch02.mp4`，对应 v007 的 00:16–00:29。托贝与贝体使用生成纹理，食指和接触过程为三维重建。工程在 `Projects/EP01-pearl/v007/motion02/`。复用原声和字幕。执行复制与试播时连接中断，输出目录副本待核。

**Motion01 原版保留。** 在 `D:\KloseVideo\Output\EP01-pearl\Motion01\EP01-v007-Motion01.mp4` 中，00:13 开壳、00:22 珍珠囊两段待审。尚未替换正片或重渲整片。

**Look04 六张高清静帧保留供对照。** 本机打开 `D:\KloseVideo\Output\EP01-pearl\Look04\EP01-Look04.html`。按 1–6 选图，点击看原尺寸。工程位于 `Projects/EP01-pearl/v007/look04/`。6 张 16 位 PNG 和 6 个 Cycles 工程已回读，参考及检查记录见 `references.json`、`render-check.json`。大珠母贝依据物种资料重建，珍珠囊是三维教学示意。只交完整选片，未接近纪录片质感的测试稿留在工程区。保留旧版和原声。

**全片审看版 Review01 保留。** 本机 `D:\KloseVideo\Output\EP01-pearl\EP01-v007-Review01.mp4` 及同名 SRT。1920 × 1080、30 fps、8 分 35 秒，共 15,450 帧，含配音、模拟环境声、原创配乐及中文字幕。MP4 已含字幕，播放时关闭外部字幕以免重叠。文件和制作临时目录只写 D 盘。

[EP01 任务单](video/episodes/EP01-pearl/README.md)记录原声、画面、字幕和检查结果。本机 `Projects/EP01-pearl/v007/production01/` 内的镜头表、音轨与剪辑记录供下次修改。[时间线 01](video/episodes/EP01-pearl/EP01-v007-assembly.xml)仅为样片阶段预排，保留溯源。指尖新版、另外两段和其余静帧未经确认，保留原剪辑。未做儿童试映。[系列规范验证](https://github.com/whisper-wind17/English/actions/runs/49445818821)为此前的构建、发布校验与 42 项回归测试记录。

## 英语学习

更新：2026-11-02。本轮：新概念英语一全册词汇合入。

## 当前检查点

全册906条来源记录均完成显式目标义项映射，形成889个学习目标；前150条照片事实保持，后756条由独立SourceSense审核记录绑定来源指纹。原始来源、首批决定和旧审核不改写。不将旧版网络参考升级为2022智慧版逐页实物核验。

全册目标618个复用旧身份，271个为新词或独立义项（含首批41个）。本次续批新增230个ID：KV003057–KV003286；旧3,056个身份完整保留。已有58条呈现补提示或按原例句收窄释义，9个旧library-held目标准入，明确暂停的重复目标不解除。

本次Vocabulary发布由2,995增至3,226；allowed3,177、held49。新增发布231条含230个新身份及既有库存with。Expressions仍176条；模板不变。具体release_id、SHA256和动态数量读取 `anki/klose/releases/current.json`。

四年级前221个目标保持；新概念段782个目标，另107个新概念目标沿用更早四年级位置。后续仍为五六年级、第三方。已学卡调度归Anki，GitHub不写FSRS或历史。

## 验证与边界

新增全册覆盖门禁、来源义项指纹、每个批次封存哈希；完整pipeline、确定性复建、回归和独立事务对账通过后才随事务保存本检查点。真实Git历史验证由远端最终事务/PR执行，不用本地浅快照冒充。报告：`anki/klose/review/nce1_reconciliation/full_book_transaction_validation.json`。模型审校凭据不是家长人工确认，也不代表学习效果。

当前全册任务文档：`docs/NCE1_FULL_BOOK_RELEASE.md`；设备导入：`docs/NCE1_FULL_BOOK_IMPORT.md`。旧检查点原样归档 `docs/archive/checkpoints/2026-11-02-before-nce1-full/NEXT.md`。

## 设备与学习状态

2026-11-02 用户已确认 Windows Anki Desktop 将全册正式 `Klose Vocabulary` CSV 导入现有 Collection，并成功执行 Desktop → AnkiWeb Sync。导入结果截图：文件 3,226 条；273 new、2,800 updated、153 already present，旧 2,953 条均按 `NoteID` 匹配（未新建第二套 Note Type），`UserMemo` 未映射。对应仓库 `release_id=50dca1d95a9f2c9f307672d2117f0683fe1c84ec2813d7437872aae42bf50e2f`；仓库预期文件 SHA-256 为 `ff2b4e747c2015dc09aa71165ebc685f5a31b512a4fdba2e39a81df9ef241831`，设备本地未提供独立哈希计算，不声称逐字节验收。

完成设备抽查：一张旧 Review 卡保有 3 条历史复习记录以及 FSRS / Interval 信息；一张新卡 Reviews=0；`LearningOrder` 空值 49 张，与 held 数一致，未暂停的 New 卡中空值 0；2965 张未暂停 New 卡经升序 Reposition，`000198` 对应 `New #1`，四年级与新概念交界和出卡配置已由用户检查。**仅为抽样与用户确认，不能推断所有卡均已逐张验收。**

**iPad 仍未收到同步与复习历史抽查的用户确认**，故当前设备 rollout 状态保留为 Desktop 已同步、iPad 待验收；不把整个 release 标为跨设备完成。设备凭据写在 `anki/klose/releases/device_receipts.json`，未修改仓库的学习内容、NoteID、Release、FSRS 或调度数据。Expressions 本次未重新导入，沿用此前已确认的 176 条；学习反馈仍为 `awaiting-observation`。
