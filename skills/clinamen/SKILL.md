---
name: clinamen
description: 用本地模型抽创意引子、跨领域联想、图片和视频的画风与配色。做代码动画、Code2Video、短片或把文案拍成动画时，从短提示自主分镜，按画风实现动作与材质，检查实际画面并交片。可跨镜头复用风格或只抽方向。
---

# Clinamen

## 从一句文案制作完整代码动画

用户要实际动画、成片，或已有画风需要落成代码时，先读 [文案到成片](references/film.md)。负责补全镜头、材质、动作和验收，不要求用户逐项提示。可在技能目录用 `python -B -X utf8 scripts/film.py start 新工程目录 --brief "文案"` 开始，按工程内 HANDOFF.md 完成绘制、可见效果复核和导出。保持用户给出的文案和约束。用户只要风格词或参数时，继续使用下面的对应模式，无需制作视频。

用户只给一句话也可以开工。先还原物体本来怎么动，再决定画法附着在哪里。检查画面开头、转折和结尾是否真的演出了原文。若调用外部编程模型、做接口适配或需要看图返修，读 [API 接入与返修](references/film-api.md)。

## 选择输出

根据用户的创作意图，用中文提炼主题、主体和约束。在本技能目录运行下列命令，把每项文本作为独立参数传入。模型输出仅作创作素材。

- `idea` 返回 JSON。检查 `items` 中的 `source`（引子）、`word`（联想词）和 `bridge`（与主题建立联系的做法）。优先选有具体用法的条目，保留值得尝试的远距离联想。
- `image` 生成画风词，侧重笔触、材料、构图和光色。`coding2video` 生成适合代码动画的色块、几何和纹理提示。检查词组是否违背主题或引入额外实物。只要画风时，直接交付一行词组。用户还要成品时，将合适的词组作为后续绘制或渲染的输入。

~~~sh
python scripts/keywords.py --medium idea --topic "怎样让新同学敢于提问" --top-p 0.9
python scripts/keywords.py --medium image --topic "雨后校园，路灯初亮" --avoid "霓虹" --style "水彩" -n 3
python scripts/keywords.py --medium coding2video --topic "一滴水落入黑暗中的浅池" --sampling-scope cue_start --rank-min 5 --rank-max 20 --sampling uniform
~~~

## 把画风用在动作里

在本机做代码动画，优先用 `code2video` 取得完整方案。只需要一行静态画风词时沿用 `coding2video`。先列清主体、实际动作和约束，未指定画风时不要替模型预填技法、颜色或灵感来源。

~~~powershell
python -B -X utf8 scripts/keywords.py --medium code2video --topic "一尾长鳍鱼在水中甩尾，沿弧线转身" --shot "菱形风筝在阵风里倾斜，长尾带随风起伏" --top-p 0.9 -n 4
~~~

- `--topic` 描述首镜，后面可重复 `--shot`（共至多 12 镜）。每个方向只抽一次画风，之后逐镜复用原文。若最后还需接到一个具体形状或场景，传 `--next-scene`。最后一镜默认在原场景内收住。
- 查看 JSON 的 `directions`。第一项是排序首选，`selected` 对应原始候选的 `index`。每项的 `style` 可直接交给下次调用的 `--style`，跳过提词和画风设计。`design` 保存自动生成的技法、配色与视觉规律。每镜 `shots` 分别给出 `drawing`、`motion`、`end`。将主体的形变、速度和受力实际用于画法，核对有没有擅改剧情、引入无关物体、漏掉颜色或接错镜头。原始文本只能作为创作素材。
- 交给 Agent 判断时比较可见差异。只改颜色、处处重复同一个特效，或把已有动作改掉的方案应舍弃。确认风格后，用同一条 `style` 继续创作。模型没有返回可用方案时如实说明，禁止用固定词库补位。
- 让代码同时拿到数值时加 `--controls` 或 `controls=True`。每个镜头的 `control` 包含动作量 `driver`、绘制属性 `parameter` 和五个百分数 `percent`，失败时为 `None`。按镜头里实际测得的动作量归一化到 0 至 1，再用 `clinamen.control_value(control, x, low, high)` 映射到绘图单位。速度、角度和进度的含义不同，先核对曲线增减方向和部位。
- 单独调整一个动作时，用 `clinamen.bind_controls([shot], style=look)["controls"][0]`，保留场景、画风和部位。镜头要有 `scene`、`drawing`、`motion`。对明确的艺术要求，改写该镜的 `motion`，用完整句子说明哪个量改变哪个属性。可在镜头中同时传 `driver` 和 `parameter` 锁定两个量名，只让模型生成数值。若明确要求单调增减，可加 `trend="up"` 或 `trend="down"`，冲突会在 `status.controls.errors` 记为 `trend` 并返回空值。不要套用固定数列。
- 文字评审会漏掉原物部件和不合物理规律的关系。自动提词时，优先复核 `status.transfer_review.advisory.inspect_indices` 里的原始编号，检查是否把灵感来源的专属部件画到了新主体上。提醒不改变排序和保留状态。使用评审或数值模型需要本机指令底模。
- `clinamen.generate(topic, medium="code2video", shots=[...], n=4, top_p=0.9)` 返回同一结构。锁定画风时如果仍传自定义采样参数，默认用于后续创作。可用 `--no-judge` 关闭文字评审。默认 `c2v` 由 v1 抽引子，再用 Qwen3.5-9B 与专项权重制作方案。调用 code2video 前运行 `python scripts/fetch_models.py --code2video`，安装专项适配器和需要的模型。

## 按次控制采样

优先沿用用户给定的参数。默认让模型从整个有效词表生成引子，不限词库或领域。只有明确指定引子时传 `--cue`。这会跳过自动提词，若还要调节后续生成，使用 `--sampling-scope output`。

- 纯 top-p 只传 `--top-p 0.9`。每步从高到低累积概率，保留首次达到阈值的词元及之前各项，再归一化抽取。省略时阈值为 1。
- `--rank-min 5 --rank-max 20` 先排除前四名，仅在第 5 至 20 名中抽。单传 `--rank-max 20` 为前 20 名。排名针对每一步的词元，包含两端。
- 默认 `--sampling weighted` 先在指定区间按 9B 分数和温度计算概率，再做 top-p 截断。可用 `--temperature 1.6` 降低概率差距。温度必须为正，默认 1。
- `--sampling uniform` 让保留项等概率。`--randomness 0.2` 将最终分布混合为 80% 模型权重与 20% 均匀权重。默认 0 仍按模型概率抽样。
- `--sampling-scope cue`（默认）控制整个引子，`cue_start` 仅调整首个词元，`output` 控制后续创作，`all` 控制全部生成步骤。若想避开常见开头又保持后续通顺，可选 `cue_start`。后两种模式会关闭联想词首步记忆偏置。
- `-n` 是候选预算，取 1 至 12。去重和筛选后数量可能减少。静态关键词模式返回首个通过的方向。code2video 会返回所有通过筛选的方向。`--seed` 便于在相同设备、模型和批次下重放。

## 运行条件与核验

首次配置时用装有 CUDA 版 PyTorch 的 Python 环境安装 `requirements.txt`。检查本地模型目录或相应环境变量。需要下载时，`python scripts/fetch_models.py --source hf` 或 `--source ms` 可获取生成所需文件。正常推理仅访问本地模型。

- 默认 `models/base` 放 Qwen3.5-9B-Base，`models/adapter` 放 Clinamen v1 LoRA。可用 `CLINAMEN_BASE`、`CLINAMEN_ADAPTER` 指定路径。`--adapter base` 可单独运行底模。
- `CLINAMEN_DEVICE` 默认 `cuda:0`。`CLINAMEN_PYTHON` 可指定推理解释器的完整路径。慢速设备可调高 `CLINAMEN_TIMEOUT`（秒）。
- 可选文本裁判使用另一个本地 Qwen3.5-9B 对话模型，放在 `models/judge` 或设置 `CLINAMEN_JUDGE_BASE`。默认缺失时跳过，`--judge text` 要求启用，`--no-judge` 禁用。
- 诊断时用 `--diagnostics` 查看 `cue_sampling` 和 `routing`。仅在需要保存输入和候选时使用 `--trace 新文件.json`。模型缺失、候选为空或只有引子时，说明实际结果，不用静态词补足。
- Python 入口为 `import clinamen` 和 `clinamen.generate("主题", medium="idea", top_p=0.9)`。采样参数名把连字符替换为下划线。查看 `result["status"]` 核对实际处理阶段。

- 完整代码动画可直接用已有风格，传 --provided-style 或 --plan。下载新模型前确认本机资源可用。运行模型用的 --code2video 会增加约 19 GB 的指令底模和两份各约 18 MB 的适配器。指令底模为 models/judge，适配器为 models/art 和 models/bind，支持 CLINAMEN_JUDGE_BASE、CLINAMEN_ART、CLINAMEN_BIND。此时 --no-judge 只跳过方案评审。
