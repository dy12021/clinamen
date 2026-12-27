# Clinamen

**创意 = 随机 + 判断。** 给本地 9B 模型一个创作任务，Clinamen 会从整个有效词表抽取引子。它能给每个引子写出一种用法，也能为图片或动画生成多组画风词，按主题匹配程度排序后返回一组。

[Agent Skill](skills/clinamen/SKILL.md) · [Hugging Face](https://huggingface.co/dy12021/Clinamen-9B-LoRA) · [魔搭 ModelScope](https://modelscope.cn/models/dy12021/Clinamen-9B-LoRA) · [安装](#安装) · [采样参数](#采样参数)

*Clinamen is a local Agent Skill for Chinese creative associations and visual style prompts. Install with `npx skills add dy12021/clinamen --skill clinamen`, then run the setup commands below from the installed skill directory. It returns text for people and downstream creative tools.*

## 让 Clinamen 给自己的宣传片选画风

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

## 微调的实际效果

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

**只用命令行或 Python** 也可以直接克隆仓库。

~~~sh
git clone https://github.com/dy12021/clinamen.git
cd clinamen/skills/clinamen
~~~

接下来在包含 `SKILL.md` 和 `requirements.txt` 的**技能目录**中操作。安装 Skill 只会取得脚本和说明，还需要本地模型与 Python 依赖。

### 2. 准备推理环境

- 已验证的环境为 Windows、Python 3.11、PyTorch 2.11.0 + CUDA 12.8、Transformers 5.15.0、PEFT 0.19.1。完整版本见 [requirements.txt](skills/clinamen/requirements.txt)。
- 默认以 BF16 在一张 NVIDIA GPU 上运行。RTX 3080 20 GB 实测可用，建议预留一张至少 20 GB、支持 BF16 且有足够空闲显存的卡。多张卡的显存不会自动相加。
- 生成所需的底模文件约 18.84 GB，适配器约 18.17 MB。模型目录建议预留至少 22 GB，Python 环境和可选裁判另计。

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
| 可选文本裁判 | 单独的 Qwen3.5-9B 对话模型，放在 `models/judge` 或设置 `CLINAMEN_JUDGE_BASE`。下载脚本不包含裁判 |
| 设备和超时 | `CLINAMEN_DEVICE` 默认 `cuda:0`，`CLINAMEN_TIMEOUT` 可设单次模型进程的超时秒数 |

- v1 训练了最后 8 层中的 42 个 LoRA 分支，共 4,538,368 个参数。训练使用 240 条合成样本，开发集与留出集各 60 条，发布第 2 轮权重。适配器须配合底模使用。
- 引子生成时不传入主题。模型生成完整引子后，再检查格式、重复项、主题和排除词。通过 `--cue` 可手动指定引子。构建联想与生成画风时才会用到示例。
- 视觉候选先排序，再做约束检查和可选判断。裁判只否决，不重排。`--judge auto` 默认在未安装裁判时跳过判断，`--judge text` 要求启用，`--no-judge` 关闭。生成进程先退出，再按需启动裁判。
- 高温或大范围等概率采样可能产生残缺文字。重试后仍可能少于所请求的数量。查看 `status.output` 区分正常结果、只有引子（`host-cues`）和空结果（`empty`）。程序不会用预设词替补。
- 用 `--diagnostics` 查看阶段参数、保留数和首词元排名。需要逐步复核时，`--trace run.json` 会写入新的文件，其中包含原始输入和候选。模型、设备、批次及数值精度都可能改变结果，即使种子相同。

## 验证

在仓库根目录执行以下命令。测试使用 CPU 张量、小型模拟分词器和模型进程替身，覆盖抽样分布、边界、按次传参、格式、校验失败与重放，无需下载模型。

~~~sh
python -B -m unittest discover -s tests -v
~~~

上面的模型示例展示一次实际运行，CPU 测试验证程序行为。两者都无法说明不同创作任务中的普遍质量提升。
