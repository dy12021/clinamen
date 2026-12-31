# Clinamen 3.0 使用指南

[返回项目](README.md) · [Agent 指令](skills/clinamen/SKILL.md) · [精确安装清单](skills/clinamen/scripts/clinamen_runtime/adapters.json) · [Hugging Face](https://huggingface.co/dy12021/Clinamen-9B-LoRA/tree/main) · [魔搭](https://modelscope.cn/models/dy12021/Clinamen-9B-LoRA/files)

## 从一个短需求开始

> 做一条好看的动画短片，电车驶过街道。

把这句话交给已安装的 `$clinamen` 就可以开始。它可以先试几种画法，再选择电车、街道、轨道如何摆放以及镜头如何跟车。编程 Agent 负责把方案画出来、检查并交片。单独运行命令行时，代码要由你或你的创作 Agent 完成。

想让电车保持原来的构图，只试画风，省略 `--staging`。想让车型、行驶方向等保持不变，直接把条件写进文案。只想使用已有设计时，传 `--style` 或在 film 工程导入 `--plan`。

## 安装与升级

克隆仓库后从根目录开始。下文其余命令都在 `skills/clinamen` 中执行。如果使用 [发布页的 Skill 安装包](https://github.com/dy12021/clinamen/releases/tag/v3.0.0)，请直接进入解压后的 `clinamen` 目录，跳过第一行 `cd`。建议用 Python 3.11 的独立环境。先按 [README 的推理环境](README.md#安装) 安装适配显卡的 PyTorch，再装其余依赖。渲染、视频审阅需要系统 PATH 中的 ffmpeg 和 ffprobe。只有建立素材工程、编码动画与做画面核验时才需要浏览器渲染环境。

~~~sh
cd skills/clinamen
python -m pip install -r requirements.txt
python -m pip install -r references/requirements-film.txt
python -m playwright install chromium
python scripts/fetch_models.py --studio --source hf
python scripts/fetch_models.py --studio --check
~~~

魔搭用户把 `--source hf` 换成 `--source ms`。完整常用配置会下载两个 9B 底模，建议预留 45 GB 磁盘空间。仓库里的 ZIP 只含 Skill 和代码。已有旧版时先更新 Skill，再运行相同下载命令。v1 和旧版 art、bind 的权重字节保持不变。下载器先核对已有文件，再补缺失部分。发现同名异版文件时会停止，请另选目录或保留旧版后再安装。

| 只需要的功能 | 传给 `scripts/fetch_models.py` 的选项 | 具体内容 |
|---|---|---|
| 引子、点子、单行画风 | 无 | Base 和 v1 |
| 动画分镜、整幅画面、动作控制 | `--code2video` | 两个底模及 adapter、art、bind、frame、impression02 |
| 视频或软件的执行提示 | `--vibe` | 两个底模及 adapter、art、impression02、prompt、review |
| 只看渲染结果 | `--vision` | 指令底模和 eye02 |
| 日常完整配置 | `--studio` | 上述方案的并集 |
| 只下载指定权重 | `--role frame --role impression02` | 可重复指定，跳过底模 |
| 研究或离线部署 | `--all-adapters` | 19 份文本 LoRA 和 3 份视觉头，含历史实验，不下载底模 |

`--check` 全程离线，按文件长度和 SHA-256 逐项核对。其余配置可配合 `--adapter-only` 或 `--base-only`。两个底模分阶段加载。推荐一张有足够空闲显存的 20 GB BF16 显卡。`CLINAMEN_DEVICE=cuda:1` 可选第二张卡。不要把两个占满显存的请求同时放到同一张卡上。

模型默认放在技能目录的 `models/` 下。`CLINAMEN_MODELS` 可统一设置根目录，分项路径优先，例如 `CLINAMEN_BASE`、`CLINAMEN_JUDGE_BASE`、`CLINAMEN_ADAPTER`、`CLINAMEN_IMPRESSION02`、`CLINAMEN_EYE02`。`CLINAMEN_PYTHON` 指向带推理依赖的 Python 解释器，宿主可以使用独立的渲染环境。

## 1. 创意、插画和海报

~~~sh
python scripts/keywords.py --medium idea --topic "等电车的几分钟能做什么？" --top-p 0.9 -n 4
python scripts/keywords.py --medium image --topic "海边电车旅行海报" --temperature 1.15 -n 3
~~~

默认从有效词表采样。没有内置题材库。`--cue` 可明确指定引子。只写 `--top-p 0.9` 即可纯核采样。`--rank-min 5 --rank-max 20 --sampling uniform` 从第 5 至第 20 名等概率抽取。换成 `--sampling weighted --temperature 1.2` 则用温度调整后的模型概率。`--randomness` 控制候选内均匀分布的混合权重。默认只改引子，传 `--sampling-scope all` 可扩展到后续自由生成。更多示例见 [采样参数](README.md#采样参数)。

## 2. 短片、长介绍片与游戏画面

~~~sh
python scripts/keywords.py --medium code2video --topic "电车驶过街道" --staging --controls --abstraction impression02 --frame-mode auto --top-p 0.9 -n 2 --trace tram-trace.json
python scripts/film.py start my-film --brief "介绍一家虚构的计时器公司" --beat "面包师双手沾满面粉" --beat "他用手背翻转计时方块" --beat "面包出炉，方块亮起" --staging --seconds 70 -n 3
~~~

- `--staging` 单独抽取空间关系，生成场景、构图、调度、运镜和落幅。某个方向缺镜头时会淘汰，不从另一稿拼补。显式引子优先。
- `--abstraction auto` 在安装 impression02 时启用两步提炼。先提炼触感、节奏和光色，再单独生成技法。未安装则沿用原始 art。传 `impression02` 强制新版，`original` 回到早期设计阶段，`structure01` 复现上一轮，后者需要先用 `--role structure01` 下载。明确给定画风则跳过画风重抽。
- `--frame-mode auto` 视本地安装情况启用整幅指导。`required` 要求每个保留镜头都得到五项指导，缺失就报错。`off` 关闭。`--controls` 提供动作到笔触的联动曲线，失败项用 null 表示。
- 查看 `directions` 和 `selected`。编号来自候选的 `index`，不一定连续。`status` 报告实际采用的模型和入选数量。若结果为空，保留失败信息再调整请求。新建的追踪文件可能包含原始引子、文案和被淘汰项，应留在本地。
- 对长片，把一个段落的主要动作作为一个 `--beat`，一次最多 12 镜。跨段用上一段的 `style` 继续，保持场景和主体设定。时长控制渲染帧数，无法保证故事节奏。
- Agent 读工程的 HANDOFF.md，完成 film.json、scene.js 后执行下列命令。`--plan` 接受已保存的方案。已有画风文本且不需要模型时，用 `--provided-style`。详见[绘制与验收](skills/clinamen/references/film.md)。

~~~sh
python scripts/film.py proof my-film
python scripts/film.py render my-film
~~~

## 3. Vibe Coding、小游戏与视频提示

~~~sh
python scripts/vibe.py --domain coding --topic "做一个横版打怪闯关小游戏" --out game-ideas -n 3
python scripts/vibe.py --domain video --topic "给虚构的计时器公司写一支介绍片" --out brand-ideas -n 3
python scripts/vibe.py --domain code2video --topic "电车驶过街道" --out tram-ideas -n 3
~~~

实验性功能，支持 2 至 6 稿。先由 v1 抽引子，经 impression02 提炼成独立画法，再由 prompt 写执行提案、review 比较完整的提案。画法本身仍可能出现来源物的局部特征，请审查原稿。查看输出目录中新生成的 `route.json`。`outputs` 存方案，`usable_indices` 列出字段齐全且生成未被截断的项，`selection` 是双向比较后的建议。只有一稿、顺序翻转后判断冲突或并列时可能没有首选。检查 `decision`，不要把空值当成第 0 稿。每次请指定新目录。

**怎么复核**　用种子 73152 生成车站网页提案时，三稿给出了薄釉卷收、厚彩堆嵌、砂面挤印三种画法。第二稿从“茶壶”提炼出暖灰橙面与近实远虚，车站界面没再出现壶口、壶底。三稿字段都齐全，部分验收句仍重复，比较出现并列，返回 `manual_review` 和 `selection=null`。此时请回到原始需求，逐项确认能否点选车站、到站时间是否随选择更新。

编码 Agent 还要实现交互并实测。例如横版游戏需要运行关卡，验证跳跃、受击、击败敌人和重试。文字比较不会玩游戏。实际画面可以继续交给视觉头。

## 4. 直接比较图片和视频

~~~sh
python scripts/review_renders.py A.mp4 B.mp4 --take 1 --device cpu --trace review.json
python scripts/review_renders.py draft1.png draft2.png --recent last.png --fixed-layout --trace surface.json
~~~

输入本地同题作品，`selected` 为从零开始的下标数组。`raw_ranking` 为单看偏好的顺序。`similar` 标出与近期作品或已选稿过近的候选，`unfilled` 是未填满的名额。`--diversity 0` 只看偏好。仅在本来就要保留同一构图时加 `--fixed-layout`。视频均匀覆盖九个预定位置，极短视频会去重。结果不能判断长程动作是否流畅、信息是否准确或游戏是否好玩。

默认 `eye02` 使用视觉编码器的合并层及训练得到的低维基底。`--head eye01` 与 `--head eye02-r8` 分别用于早期方案和同数据秩 8 对照。先以 `--role eye01` 或 `--role eye02-r8` 下载，会同时安装所需的中心化统计。视觉权重使用专用读取器，切勿直接加载到语言模型的 PEFT 接口。

## 5. Python 调用

~~~python
import clinamen

result = clinamen.generate(
    "电车驶过街道", medium="code2video", n=2, top_p=.9,
    staging=True, controls=True, frame_mode="auto", abstraction="impression02",
)
for item in result["directions"]:
    print(item["index"], item["style"], item["shots"][0].get("frame_direction"))

route = clinamen.vibe("做一个横版闯关游戏", domain="coding", n=3, out="new-game")
review = clinamen.review_renders(["A.mp4", "B.mp4"], fixed_layout=True)
print(review["selected"])
~~~

在你的宿主应用中，`clinamen.generate_distinct(...)` 是强制两步提炼的便捷入口。`review_renders` 和 `vibe` 由独立进程执行。使用 API 编程模型的宿主负责授权、传递所选方案和审查生成代码。模型生成的文本只作数据使用。详见 [API 集成](skills/clinamen/references/film-api.md)。


## 评测与数据来源

一次 3.0 发布检查中，用“电车驶过街道”、自动引子、种子 97 和纯 top-p 0.9 生成两稿。两稿都有场景调度。一稿缺数值曲线，另一稿缺完整整幅指导。因此在调用端要分别检查 `shot.get("control")` 和 `shot.get("frame_direction")`。严格模式只约束整幅指导。若两者都要，请在选稿前同时检查。不同设备和批次的抽样结果可能变化。

视觉训练使用 Rapidata 的 [Text-to-SVG Human Feedback Benchmark](https://huggingface.co/datasets/Rapidata/text-to-svg-human-feedback-benchmark)（[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)）子集。对渲染图筛选、缩放、查重并按文案分组。训练含 78 条文案、14,215 对比较。另用 Rapidata [2k Ranked Images](https://huggingface.co/datasets/Rapidata/2k-ranked-images-open-image-preferences-v1)（[Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0)）做跨画风检查，没有用它选模型。两套数据都未随项目分发。

| 视觉头 | 新文案测试 | 场景留出 |
|---|---:|---:|
| 第一轮 eye01 | 58.34% | 59.16% |
| 同数据秩 8 对照 | 69.36% | 71.18% |
| 默认 eye02，秩 4 | 68.75% | 70.20% |

测量的是按文案等权的同题图对偏好方向一致率，各组只有 17 条独立文案。选择秩 4 的依据是验证交叉熵。秩 8 的两项测试值都略高，重采样差异区间包含零。不可据此断言小头更准、画风一定分散，或把图对指标当作整部作品的质量分。
