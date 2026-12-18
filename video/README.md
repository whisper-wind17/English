# Klose 自然科普视频制作能力地图

[系列制作要求](SERIES.md) · [项目进度](../NEXT.md) · [EP01《珍珠的生成》任务单](episodes/EP01-pearl/README.md) · [本机自检](preflight.py)

本系列以 **BBC 自然纪录片的叙事品质** 为标杆，面向 **9～12 岁儿童**。每集先读[系列制作要求](SERIES.md)，用 Markdown 维护主稿，HTML 审稿，定稿后再导出 PDF。

**从这里接手**　2026-12-18 · [EP01 v007 旁白与逐秒分镜](episodes/EP01-pearl/README.md)已通过内容审核，定稿 PDF 及无声分镜预演已完成。D 盘 Projects、Output、Voice 与 Blender 实际渲染已通过自检。D 盘 MCP 已验证。两段旁白各合成一次。全片 Review03 已加入实拍、研究照片与电镜资料，延续无人物、无手部方案。先审 `Output/EP01-pearl/EP01-v007-Review03.mp4`，同目录 `EP01-v007-Compare.html` 可切换旧版与新版。工程和分镜见本机 `Projects/EP01-pearl/v007/production03/`。检查实物参考、解剖含义与资料来源，再看原尺寸特写、接触处及关键背面。测试图留在工程区。后续剪辑直接复用现有原声。

## 在 Klose-Learning 新开本地对话

> 继续 EP01《珍珠是如何生成的？》v007。读取 https://github.com/whisper-wind17/English 的 main，依次查看 AGENTS.md、NEXT.md、video/SERIES.md、video/README.md 和 EP01 任务单。按能力地图在本机自检，先看 EP01 任务单和 Review03，按 production03 的 shots03.json 核对剪辑，按 sources.md 区分实拍、研究资料和三维示意。全片不展示人物或手部，保留原文中“指尖”的叙述，保留旧版工程和媒体，依据视觉审稿进度继续。两次授权已使用，配音直接复用，勿重跑合成。

使用当前电脑的本地对话，工作文件夹包含 `D:\KloseVideo`。通过 GitHub 连接器读取同一个 main 提交即可。无需克隆整个英语仓库。仓库保存流程、自检、各集方案与检查点。个人文件库或本集工作区保存私有文稿。本机保存工具、媒体、工程与缓存。没有本机工程时，单靠本仓库无法复建试片。

## 本机自检 · 无需调用百炼

只使用 D 盘的工程、输出、Voice 和临时工作区。仓库中 [preflight.py](preflight.py) 的旧默认值指向 C 盘 Voice，直接运行会在那里尝试创建测试文件。先在 D 盘建立 Voice、Temp。在含有该脚本的 D 盘目录下运行下面的命令，显式传入本次配音目录。退出码与 Voice 单项都要检查。

```powershell
$env:TEMP = 'D:\KloseVideo\Temp'
$env:TMP = $env:TEMP
$env:TMPDIR = $env:TEMP
python -B -X utf8 -c "import preflight as p, sys; p.VOICE=p.ROOT/'Voice'; sys.exit(p.main())"
```

脚本在 `Projects`、`Output` 和 `Voice` 各建随机子目录，测试写入、改名、回读和清理。前两处通过才会只读加载试片场景，将第 120 帧缩小渲染并封装成 0.5 秒静音 MP4，检查 15 帧、编码、时长和完整解码。不会覆盖场景、原声或成片。

| 结果 | 处理 |
| --- | --- |
| 退出码 0 | 两处 D 盘读写、Blender 和 FFmpeg 通过。单独看 Voice 结果。 |
| 退出码 2 | D 盘未通过。核对目录是否存在、当前本地对话是否包含该文件夹。若刚添加，保存 Project 设置并在新本地对话重测。可继续做方案，暂停正式写盘，不把大文件改落 C 盘。 |
| 退出码 1 | 查报错对应的 Blender 路径、场景、FFmpeg 或 ffprobe。修复后重跑，无需重新合成。 |
| Voice 提示 FAIL | 仍可使用可读的旧音频。准备新稿时核对 `D:\KloseVideo\Voice` 读写权限。禁止回落到 C 盘。 |

使用试片的水下背景时再做下列独立验证。Blender 场景使用 Cycles CPU，海水合成另外依赖 OpenCL。若缺环境，先用静态背景做预演，记录待修项。

```powershell
Push-Location -LiteralPath 'D:\KloseVideo\Projects\Klose_Pearl_Blender'
try {
    python -B -X utf8 -c "import gpu, numpy as np, cv2, PIL; im=gpu.Engine(320,180,np.zeros(4,'uint8'),'ocean_bg.cl').draw([0.]); print(im.shape, im.min(), im.max())"
} finally { Pop-Location }
```

本机曾返回 `(180, 320, 4) 0 255`。试片环境为 Windows 11、Python 3.11.4、NumPy 1.25.2、Pillow 10.2.0、OpenCV 4.9、Blender 4.5.17 LTS，FFmpeg 与 ffprobe 在 PATH。检查 Windows 字体 `NotoSerifSC-VF.ttf`、`msyhbd.ttc`、`msyh.ttc`、`georgiab.ttf`、`segoeui.ttf`，抽看中文是否缺字。

## 制作能力与复用边界

下表中 `Film` 和 `Blender` 分别指 `D:\KloseVideo\Projects\Klose_Pearl_Film` 和 `D:\KloseVideo\Projects\Klose_Pearl_Blender`。试片目录只读参考。先读各自的 `README.md` 和实际脚本，再把需要的源文件复制到本集独立工作目录。

| 环节 | 可用资产或工具 | 正式制作如何使用 |
| --- | --- | --- |
| 选题、核实与分镜 | GPT，逐集任务单，原始资料 | 明确一个问题和一个能检验理解的追问。把每句旁白配到可见变化，先看关键帧与无声预演。 |
| 中文旁白 | 本机 `klose-bailian` MCP，许南川 | 先核对缓存。原声与字级时间戳作为一对冻结，剪辑使用副本。 |
| 节奏与字幕 | Film 的 `Klose_Pearl_2s.wav/.json/.srt`、`sync.py` | 从真实标记生成镜头与字幕时间。保留字词、剪辑点和时间偏移的对应关系。 |
| 建模与渲染 | `D:\KloseVideo\Tools\Blender-4.5.17\blender.exe`，Blender 的 `studio.py`、`build.py` 和四个 `.blend` | 可复用光照、贝体、剖面和珍珠囊。正式版按新分镜改几何、镜头、帧区间和转场。 |
| 水下环境、字幕与合成 | Blender 的 `gpu.py`、`ocean_bg.cl`、`layout.py`、`motion.json`、`compose.py` | 用同一版时间轴生成运动、字幕与画面。Film 的 `film.py`、`ocean.cl`、`oyster.py` 是另一条试片路径，可做对照。 |
| 原创配乐与混音 | Film 的 `score.py`、`score.wav`、`mux.py` | 配乐与人声分轨，旁白出现时压低配乐。Blender 的 `audio.m4a` 已含试片人声和音乐，新稿需重新混音。 |
| 质检与交付 | 两套 `verify.py`、Film 的 `sync.py`、Blender 的 `compare.py`，FFmpeg / ffprobe | 改成当前集的预期帧数、音轨与时长再检查。交付本地 MP4、同时间轴 SRT 和可重建工程。 |

**防止旧帧混入**　`rebuild.py --models` 在 Blender 工程中会重建同名场景，`build.py` 会跳过已有非空帧。试片还写死了字幕、帧段和音轨。仅在独立副本中改脚本，逐项检查输出路径。模型、材质、相机或运动改变时用新渲染目录。只改字幕、音量或编码时复用已确认的画面与原声。

## 百炼费用与故障处理

- 迁移前的 `C:\workspace\Klose_Tools\BailianMCP\server.py` 把输入、原声、时间戳、待处理标记和缓存固定在 C 盘 Voice。旧版不接受目录链接。保留旧程序和原有文件，只读核查历史缓存、锁与待处理记录。若结果不明，停止合成，先核对用量。
- 已部署入口 `D:\KloseVideo\Tools\BailianMCP\server.py`。D 盘副本已将固定数据目录及工具说明改为 `D:\KloseVideo\Voice`，保留单次预算、路径检查、缓存键、锁、禁止自动重试与 Windows 凭据读取逻辑。原有完整缓存按摘要目录复制并核对，不删除原件。对照原脚本检查变更范围，运行同版离线测试。不得在聊天、文件或 Git 中写密钥。
- 桌面端 MCP 的 Python 命令保留，启动参数改为 `-I -B D:\KloseVideo\Tools\BailianMCP\server.py` 后重启该服务。调用 `bailian_check(network=false)`，确认返回的 `data_directory` 确实为 D 盘目标。若仍显示 C 盘或路径未验证，不在该服务执行合成。新收稿文件为 `D:\KloseVideo\Voice\narration.json`。
- 需要检查时调用 `bailian_check(network=false)`。它只检查本机凭据读取与格式，不验证云端授权。`bailian_preview()` 只预检当前收稿文件，旧稿命中不能作为新稿命中的依据。
- 评审期间用个人文件库或本集目录中的同版主稿，转入正式制作时同步到本集目录。定稿后备份旧收稿文件，确保没有并发任务，再写入仅含 `text` 和 `instruction` 的 UTF-8 JSON。正文只含需要朗读的文字。音色、停顿意图写入说明，镜头号、标注与字幕断行另存。
- 预检后核对文稿、语气、`draft_id`、估算计费字符、模型、音色与采样率。本机配置为北京 `qwen-audio-3.1-tts-plus`、`xunanchuan_v3.1`、24 kHz。本机保护上限为估算正文 2,000 计费字符、说明 500 字符，实际计费以账单为准。

| 预检或合成状态 | 动作 |
| --- | --- |
| `cached=true` 且文件完整 | 直接复用返回的 `wav` 和 `timestamps`，新增合成 0 次。 |
| 未命中，当前定稿尚未获合成授权 | 向 Kevin 展示精确文稿、说明、摘要及预计用量，等待授权。启动制作不等于授权付费。 |
| 未命中，已明确授权该稿 | 再预检确认摘要未变，按原值调用一次 `bailian_synthesize(draft_id=…)`。按已授权的稿件范围保存原声、标记、摘要和用量。分段授权逐段核对，单段至多一次。 |
| 稿件、语气或参数改变 | 原摘要及对应授权失效，回到预检。纯剪辑、字幕、背景音乐和重渲染无需合成。 |
| 超时、断线、残缺文件、`request.pending` 或锁 | 暂停合成，检查 `Voice\takes\<draft_id>\` 和百炼用量。结果不明时不重试、不删锁、不手工填缓存，不切回旧付费脚本。 |

## 每集结束时

在 `video/episodes/<集号>-<主题>/` 留下方案、来源、版本、批准状态、实际新增合成次数、相对资产路径与质检结论，更新 [NEXT.md](../NEXT.md)。Git 中不保存音视频、渲染缓存、私有凭据或整机配置。正式视频制作与英语词库发布、Anki 同步互相独立。
