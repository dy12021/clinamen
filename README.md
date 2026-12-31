# Clinamen 3.0

**创意 = 随机 + 判断。** 你说“电车驶过街道”，Clinamen 先试几种画法，也能给出场景、构图和运镜。编程 Agent 按选中的方案做出作品。拿到两段成片后，还能让视觉头直接读帧，看看哪些方案太像、哪版值得优先看。

[安装](#安装) · [使用指南](USAGE.md) · [Agent Skill](skills/clinamen/SKILL.md) · [Hugging Face](https://huggingface.co/dy12021/Clinamen-9B-LoRA) · [魔搭](https://modelscope.cn/models/dy12021/Clinamen-9B-LoRA) · [版本与下载](https://github.com/dy12021/clinamen/releases) · [六组同题动画](examples/six-pairs/README.md)

![同一个 C，在绒点弹跳和浮丝曲面两种笔法下的渲染结果](examples/studio/letter.png)

同一个字母 C。左边从“小狗”里提炼短绒的弹性，右边从“鸭子”里提炼水面浮丝与反光。画面主体始终是 C。[看两段实录与复现步骤](examples/studio/README.md)

## 一句话可以从哪里开始

| 想做的事 | 给 Agent 的一句话 | Clinamen 提供什么 |
|---|---|---|
| 构思 | 等车时能玩点什么？ | 从模型词表抽引子，提出可尝试的点子 |
| 插画、海报 | 画一张海边电车海报 | 颜色、质感和落笔方式 |
| Vibe Coding | 做个能点站名看下一班车的网页 | 界面、交互和验收建议。[体验离线网页](examples/studio/README.md#汐湾电车) |
| Vibe Video | 介绍一家做翻面计时器的公司 | 从文案到画风、场景、构图、调度、运镜和落幅 |
| 代码动画、小游戏 | 做个横版打怪闯关小游戏 | 把画法落到角色、环境、动作反馈，交给 Agent 实现并回放 |
| 选稿 | 这几版成片看起来像不像？ | 比较实际像素与轮廓，给出同题相对排序和相似候选 |

## 3.0 快速开始

完成[环境安装](#安装)后，在 `skills/clinamen` 目录执行。使用魔搭可把 `hf` 换成 `ms`。

~~~sh
python scripts/fetch_models.py --source hf --studio
python scripts/keywords.py --medium code2video --topic "电车驶过街道" --staging --controls -n 2
python scripts/vibe.py --domain coding --topic "做个横版闯关游戏" --out game-ideas -n 3
~~~

只想试界面或看看已有作品，可以直接打开[离线示例](examples/studio/README.md)，无需下载 9B 底模。只想找创意，使用 `python scripts/fetch_models.py --source hf`。

**升级说明**　v1 的全词表引子仍然保留。现在 `impression02` 分开做感受提炼和画风设计，`frame` 指导整幅画面，`eye02` 看渲染结果。`--studio` 安装日常所需的八份任务权重。两家社区共收录 19 份文本 LoRA 和 3 份视觉偏好头，含历史对照和工程测试。见[完整清单](skills/clinamen/scripts/clinamen_runtime/adapters.json)。

**效果边界**　视觉头用 14,215 对比较训练。按文案等权计算，新文案组和场景留出组的偏好方向一致率分别为 68.75% 和 70.20%，各只有 17 条独立文案。读帧不能替代检查游戏是否好玩、动作是否自然或整片叙事是否连贯。[训练和选稿说明](USAGE.md#评测与数据来源)

*Clinamen is a Chinese-first Agent Skill for creative ideation, visual direction, interactive prototypes and code-driven video. An agent implements the chosen design. The visual ranker compares rendered candidates for the same brief. See the [model collection](https://huggingface.co/dy12021/Clinamen-9B-LoRA) for model-specific installation and provenance.*

## 同一句话，加个 Skill 会怎样？

> 一条鲸从夜海跃起，溅出的水花变成了银河。

![两条鲸从同一行文案出发。左边自由创作，右边使用 Clinamen](examples/six-pairs/01/pair.webp)

左边的作者自由创作，右边的作者从 9B 给的方向里选了「疏林排刷笔绘」。留意鲸背上逐渐变密的笔束。两边各开新会话，制作工具和迭代次数可以不同。

[六组动图与 12 支源码](examples/six-pairs/README.md) · [独立任务模板](examples/six-pairs/prompts.md) · [加映，给同一辆电车换三套画法](examples/six-pairs/encore/README.md)

## 先看一段能重绘的动画

> 风吹过稻田，一只白鹭贴着水面飞远了。

![白鹭蹬水起飞，水面浮出断续的蓝色倒影](examples/heron/preview.webp)

模型抽到「釉彩水影」。我们把赭黄留给稻穗、嘴和眼睛，保留了白羽。蹬水时，群青沿着足迹扩散。掠水时，同一种颜料留下一段时断时续的倒影。[候选](examples/heron/options.json) · [镜头与参数](examples/heron/layout.json) · [绘制代码](examples/heron/scene.js)

> 折扇徐徐展开，扇面上露出一轮落日。

![纸雕折扇打开，落日随扇骨展开](examples/fan/preview.webp)

得分最高的画法还带着椅脚。创作端改选原始编号 1 的纸雕方向。把圆日画进局部表面后，扇骨就能带着它一起转。合拢时只露一线，展开时整轮落日才出现在扇心。[候选](examples/fan/options.json) · [图案和验收条件](examples/fan/material.json) · [承载面程序](skills/clinamen/scripts/clinamen_film/sheet.js)

克隆仓库后，在仓库根目录执行下面的命令。需要 Python 3.11，以及 PATH 中可用的 ffmpeg、ffprobe。首次安装依赖和 Chromium 需要联网。示例使用已保存的模型结果，重绘时不需要模型、GPU、账号或 API 密钥。

~~~sh
python -m pip install -r skills/clinamen/references/requirements-film.txt
python -m playwright install chromium
python examples/render.py fan out/fan
python examples/render.py heron out/heron
~~~

每次指定新的空目录。打开输出目录里的 index.html 可暂停、逐帧拖动和比较局部画法。film.mp4 是无声成片。只检查关键帧可加 `--check`。示例程序会运行仓库内的绘制代码，可以先查看源码。不同机器的字体、浏览器和编码器可能导致像素差异。

## 把你的文案做成动画

有读写文件、运行命令和看图能力的 Agent 可以直接接手。安装下面的 Skill 和可选模型后，试着说「$clinamen 把这句文案做成短片……」。已有画风时可以直接说沿用，或者写明颜色和限制。

| 你想做什么 | 入口 | 会得到什么 |
| --- | --- | --- |
| 抽创意或静态画风 | `scripts/keywords.py --medium idea`、`image` 或 `coding2video` | 引子和联想，或一行画风词 |
| 让画风参与动作 | `scripts/keywords.py --medium code2video --controls` | 多个方向，每个包含取色、逐镜画法、运动、收尾和可用的控制曲线 |
| 落到实际画面 | `scripts/film.py start` → 创作 Agent 绘制 → `proof` → `render` | 可编辑工程、逐帧播放器、实图核验和 MP4 |
| 给消息 API 使用 | [接口和返修示例](skills/clinamen/references/film-api.md) | 由调用方传入自己的模型客户端，支持 Responses、Messages 或通用函数 |

在技能目录中使用。第一条命令演示直接沿用画风，第二条需要下面的 Code2Video 模型。

~~~sh
python scripts/film.py start my-clip --brief "荷叶被雨滴压低，又把水珠弹了出去。" --provided-style "墨线勾叶，水珠只留一圈纸白"
python scripts/keywords.py --medium code2video --topic "荷叶被雨滴压低" --shot "叶尖弹回，水珠飞向镜头" --top-p 0.9 --controls -n 4
~~~

`start` 建立工程。创作 Agent 读 HANDOFF.md、完成 film.json 和 scene.js、检查实际画面并交片。仅用消息模型时，宿主需负责运行、审阅和渲染。默认不会上传素材。收到的代码在暂存阶段不执行，请审阅后再在隔离环境运行。图案数量、运动和像素位置可以测量，画面是否好看、动作是否讲清楚仍需看成片。[完整制作步骤](skills/clinamen/references/film.md) · [模型和限制](CODE2VIDEO.md)

## 早期实测 · 让 Clinamen 给自己的宣传片选画风

这次调用只给出影片的用途和需要介绍的内容，没写颜色、媒介或画面主体。

> 为 Clinamen 自己的宣传视频抽一套画风和配色。介绍“创意等于随机加上判断”，展示 Agent 怎样调用模型生成创意联想和画风词，以及微调前后的实测效果。

**随机。** 模型抽到茶杯、球、龙胆泻肝丸、大象和手表。引子「球」的首词元排名第 591。当时的纯 `top_p=0.9` 保留了 3,589 个词元，因此这一步有机会抽中它。

**判断。** 「大象」没有提取到可用的视觉特征，其余引子形成四组候选。模型把「球」对应的方案排在首位。另一个本地文本模型复核后，四组都保留，排序没有改变。

| 模型抽到的引子 | 生成的属性或画风节选 |
| --- | --- |
| 球 | 中间一条宽弧把圆分成两半 |
| 茶杯 | 银灰杯面浅弧纹，杯底细粒碎光 |
| 龙胆泻肝丸 | 细点银粉，深靛底橙黄丸 |
| 手表 | 墨青底白灰反边，细纹藏暗部 |

首选方案的完整输出如下。

> 中间一道宽阔弧线，把圆面分成左右两部分，上半部用青蓝净色，下半部用米黄浅灰，弧线交界处保留浅白窄边，上半面中央印一个深色小三角，下半面中央印一个深色小三角形

模型同时提到了左右和上下。我们让圆面从左右分区转到上下分区，把这处方向差异用作转场。下图是根据这组词绘制的示意，动画由外部程序渲染。可查阅[本次请求、排序和筛选记录](examples/self-promo.json)。

![青蓝与米黄的圆面通过旋转从左右分区变成上下分区](examples/direction.svg)

## 早期实测 · v1 微调效果

在固定引子的动画画风词测试中，底模有 **64/100** 次满足首行格式和字面限制，v1 为 **88/100** 次。检查要求给出 5 至 9 个以中文逗号分隔、无需清洗的词组，避开禁词，不直接带入题外引子。两组都用 20 道留出题，每题 5 个种子，采用相同的旧版解码设置，关闭排序和裁判。这个测试早于当前的全词表提词流程，未评价创意质量或人的偏好。详见[模型卡](https://huggingface.co/dy12021/Clinamen-9B-LoRA)。

## 安装

### 1. 选择一个入口

**Codex** 可使用[内置技能安装器](https://developers.openai.com/codex/skills/)。把下面一行发给 Codex。

~~~text
$skill-installer 请安装 https://github.com/dy12021/clinamen/tree/main/skills/clinamen ，并告诉我技能安装目录。
~~~

**其他支持 Agent Skills 的工具** 可用 [Skills CLI](https://github.com/vercel-labs/skills) 选择目标 Agent。

~~~sh
npx skills add dy12021/clinamen --skill clinamen
~~~

**直接下载**　[Skill 安装包](https://github.com/dy12021/clinamen/releases/download/v3.0.0/Clinamen-Skill-v3.0.0.zip) · [SHA-256](https://github.com/dy12021/clinamen/releases/download/v3.0.0/Clinamen-Skill-v3.0.0.zip.sha256)。解压后进入含有 `SKILL.md` 的 `clinamen` 文件夹。ZIP 内附使用指南，权重单独下载。

**只用命令行或 Python** 也可以直接克隆仓库。

~~~sh
git clone https://github.com/dy12021/clinamen.git
cd clinamen/skills/clinamen
~~~

接下来在包含 `SKILL.md` 和 `requirements.txt` 的**技能目录**中操作。需要自动提取画风时，再配置本地模型。只用现成画风时，可直接安装上面的渲染依赖。

### 2. 准备推理环境

- 已验证的环境为 Windows、Python 3.11、PyTorch 2.11.0 + CUDA 12.8、Transformers 5.15.0、PEFT 0.19.1。完整版本见 [requirements.txt](skills/clinamen/requirements.txt)。
- 默认以 BF16 在一张 NVIDIA GPU 上运行。RTX 3080 20 GB 实测可用，建议预留一张至少 20 GB、支持 BF16 且有足够空闲显存的卡。多张卡的显存不会自动相加。
- 基础模式的底模文件约 18.84 GB，v1 适配器约 18.17 MB。基础模式建议预留至少 22 GB，`--studio` 含两个底模，建议预留 45 GB。Python 环境的磁盘用量另计。

在已激活的 Python 3.11 虚拟环境中执行。下例使用 CUDA 12.8 版 PyTorch。其他环境可参照 [PyTorch 安装说明](https://pytorch.org/get-started/previous-versions/)选择对应构建。

~~~sh
python -m pip install torch==2.11.0 --index-url https://download.pytorch.org/whl/cu128
python -m pip install -r requirements.txt
~~~

### 3. 下载并校验模型

[下载脚本](skills/clinamen/scripts/fetch_models.py) 只取推理所需文件，检查大小和 SHA-256。两个来源任选其一。

~~~sh
python scripts/fetch_models.py --source hf
~~~

或从魔搭获取同一组文件。

~~~sh
python scripts/fetch_models.py --source ms
~~~

~~~sh
python scripts/fetch_models.py --check
python scripts/keywords.py --topic "怎样让新同学敢于提问" --top-p 0.9 --no-judge
~~~

`--check` 只做离线校验。已有底模时，设置 `CLINAMEN_BASE` 后可加 `--adapter-only` 只下载适配器。已有适配器也可用 `--base-only`。默认位置为 `models/base` 与 `models/adapter`。普通推理仅访问本地模型。

### 4. 选择新版工作流

以下命令择一执行。`--code2video` 包括 v1、art、bind、frame 和 impression02。`--studio` 再加入 Vibe 提示、双向文字比较与像素选稿。两者都需要两个 9B 底模，先后加载。已安装 v1 或 2.0 时，保留旧文件并运行新版安装器即可补齐缺项。

~~~sh
python scripts/fetch_models.py --source ms --code2video
python scripts/fetch_models.py --source ms --studio
~~~

安装器同时支持 Hugging Face 和魔搭。`--check` 离线核对相应配置，`--all-adapters` 仅获取全部任务权重和历史对照。渲染依赖需单独安装。[按场景选择下载范围、升级和核验](USAGE.md#安装与升级)

## 使用

### 在 Agent 中调用

~~~text
$clinamen 为“雨后校园，路灯初亮”找一组画风词。避开霓虹，只在引子开头从第 5 到 20 名等概率抽取。
~~~

若 Agent 使用的 Python 环境与上面不同，请将 `CLINAMEN_PYTHON` 设为推理环境中解释器的完整路径。Agent 需要能读取相同的模型目录。

### 命令行

~~~sh
python scripts/keywords.py --medium idea --topic "给图书馆设计一种发现陌生书籍的办法" --seed 108 -n 4 --top-p 0.9 --no-judge
python scripts/keywords.py --medium image --topic "雨后校园，路灯初亮" --avoid "霓虹" --sampling-scope cue_start --rank-min 5 --rank-max 20 --sampling uniform
python scripts/keywords.py --medium coding2video --topic "为 Clinamen 自己的宣传视频抽一套画风和配色。介绍“创意等于随机加上判断”，展示 Agent 怎样调用模型生成创意联想和画风词，以及微调前后的实测效果。" --seed 266141005517040 -n 5 --top-p 0.9 --diagnostics
~~~

`idea` 输出 JSON，`items` 中的 `source`、`word`、`bridge` 分别是引子、联想词和具体用法。`image` 与 `coding2video` 输出一行画风词。`-n` 是候选预算，范围为 1 到 12，默认 3。视觉模式只返回排序和筛选后首个合格的方向。

### Python

~~~python
import clinamen

response = clinamen.generate(
    "给图书馆设计一种发现陌生书籍的办法",
    medium="idea", n=4, seed=108, top_p=0.9, judge="off",
)
for item in response["items"]:
    print(item["source"], item["word"], item.get("bridge", "仅有引子"))
print(response["status"]["cue_sampling"])

look = clinamen.generate(
    "海面浮起一轮月亮", medium="image",
    sampling_scope="cue_start", rank_min=5, rank_max=20, temperature=1.6,
)
print("，".join(look["keywords"]))
~~~

## 采样参数

默认引子从全部有效文本词元中，按模型分数对应的概率抽取。没有预设引子词库或领域。每一步重新排名，名次从 1 开始，包含区间两端。一个引子可以由多个词元构成。

| 想要的效果 | 命令行参数 |
| --- | --- |
| 纯 top-p，不预先限制前多少名 | `--top-p 0.9` |
| 前 20 名按 9B 概率抽取 | `--rank-max 20` |
| 前 20 名各 5% | `--rank-max 20 --sampling uniform` |
| 排除前 4 名，第 5 至 20 名各 6.25% | `--rank-min 5 --rank-max 20 --sampling uniform` |
| 同一区间按升温后的概率抽取 | `--rank-min 5 --rank-max 20 --temperature 1.6` |
| 在前 20 名内混合 80% 模型分布与 20% 均匀分布 | `--rank-max 20 --randomness 0.2` |
| 让引子和后续创作都用纯 top-p | `--top-p 0.9 --sampling-scope all` |

组合参数时，[采样器](skills/clinamen/scripts/clinamen_runtime/sampling.py) 先选排名区间，按温度计算 `softmax(logits / T)`，再从高到低保留累计概率首次达到 `top_p` 的最短前缀，含越线项。重新归一化后，可按 `randomness` 混入均匀分布。默认 `T=1`、`top_p=1`、`randomness=0`，依然随机抽样。`uniform` 给最终保留的每一项相同权重。

`--sampling-scope` 默认是 `cue`，控制整个引子。也可选 `cue_start` 只控制开头，`output` 只控制后续创作，或 `all` 控制两者。后两种会关闭联想词首步记忆偏置。若每一步都排除最高分词，模型可能连标点和结束标记也选不到。优先尝试只改开头。

## 模型与运行细节

| 组件 | 配置 |
| --- | --- |
| 生成底模 | [unsloth/Qwen3.5-9B-Base](https://huggingface.co/unsloth/Qwen3.5-9B-Base) 的文本部分，`CLINAMEN_BASE` |
| 生成适配器 | [Clinamen v1 LoRA](https://huggingface.co/dy12021/Clinamen-9B-LoRA)，`CLINAMEN_ADAPTER`。默认启用，`--adapter base` 可只用底模 |
| 指令底模 | [Qwen3.5-9B](https://huggingface.co/Qwen/Qwen3.5-9B)，放在 `models/judge` 或设置 `CLINAMEN_JUDGE_BASE`。用于 Code2Video 设计、控制和可选复核，v1 单独运行时可省略 |
| 3.0 新增 | 两步提炼 `models/impression02`、整幅画面 `models/frame`、文字提案 `models/prompt` 与 `models/review`、像素审美 `models/eye02` |
| Code2Video 适配器 | 画风和动作使用 `models/art` 或 `CLINAMEN_ART`，数值曲线使用 `models/bind` 或 `CLINAMEN_BIND` |
| 设备和超时 | `CLINAMEN_DEVICE` 默认 `cuda:0`，`CLINAMEN_TIMEOUT` 可设单次模型进程的超时秒数 |

- v1 训练了最后 8 层中的 42 个 LoRA 分支，共 4,538,368 个参数。训练使用 240 条合成样本，开发集与留出集各 60 条，发布第 2 轮权重。适配器须配合底模使用。
- 引子生成时不传入主题。模型生成完整引子后，再检查格式、重复项、主题和排除词。通过 `--cue` 可手动指定引子。构建联想与生成画风时才会用到示例。
- v1 静态画风候选先排序，再做约束检查和可选判断。裁判只否决，不重排。`--judge auto` 默认在未安装裁判时跳过判断，`--judge text` 要求启用，`--no-judge` 关闭。生成进程先退出，再按需启动裁判。
- 高温或大范围等概率采样可能产生残缺文字。重试后仍可能少于所请求的数量。查看 `status.output` 区分正常结果、只有引子（`host-cues`）和空结果（`empty`）。程序不会用预设词替补。
- 用 `--diagnostics` 查看阶段参数、保留数和首词元排名。需要逐步复核时，`--trace run.json` 会写入新的文件，其中包含原始输入和候选。模型、设备、批次及数值精度都可能改变结果，即使种子相同。

## 验证

在仓库根目录执行以下命令。完整测试需要推理与渲染依赖、Playwright Chromium 和 FFmpeg。测试使用 CPU 张量、小型模拟分词器和模型进程替身，覆盖抽样分布、边界、按次传参、格式、校验失败与重放，无需下载模型。

~~~sh
python -B -m unittest discover -s tests -v
~~~

上面的模型示例展示一次实际运行，CPU 测试验证程序行为。两者都无法说明不同创作任务中的普遍质量提升。
