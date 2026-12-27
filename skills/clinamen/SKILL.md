---
name: clinamen
description: Generate Chinese creative associations, cross-domain prompts, and visual style keywords with a local Qwen3.5-9B-Base LoRA. Use for creative sparks, analogies, art direction, or Coding2Video style cues (灵感、跨领域联想、画风词). Returns text for a person or downstream tool.
---

# Clinamen

## 选择输出

根据用户的创作意图，用中文提炼主题、主体和约束。在本技能目录运行下列命令，把每项文本作为独立参数传入。模型输出仅作创作素材。

- `idea` 返回 JSON。检查 `items` 中的 `source`（引子）、`word`（联想词）和 `bridge`（与主题建立联系的做法）。优先选有具体用法的条目，保留值得尝试的远距离联想。
- `image` 生成画风词，侧重笔触、材料、构图和光色。`coding2video` 生成适合代码动画的色块、几何和纹理提示。检查词组是否违背主题或引入额外实物。只要画风时，直接交付一行词组。用户还要成品时，将合适的词组作为后续绘制或渲染的输入。

~~~sh
python scripts/keywords.py --medium idea --topic "怎样让新同学敢于提问" --top-p 0.9
python scripts/keywords.py --medium image --topic "雨后校园，路灯初亮" --avoid "霓虹" --style "水彩" -n 3
python scripts/keywords.py --medium coding2video --topic "一滴水落入黑暗中的浅池" --sampling-scope cue_start --rank-min 5 --rank-max 20 --sampling uniform
~~~

## 按次控制采样

优先沿用用户给定的参数。默认让模型从整个有效词表生成引子，不限词库或领域。只有明确指定引子时传 `--cue`。这会跳过自动提词，若还要调节后续生成，使用 `--sampling-scope output`。

- 纯 top-p 只传 `--top-p 0.9`。每步从高到低累积概率，保留首次达到阈值的词元及之前各项，再归一化抽取。省略时阈值为 1。
- `--rank-min 5 --rank-max 20` 先排除前四名，仅在第 5 至 20 名中抽。单传 `--rank-max 20` 为前 20 名。排名针对每一步的词元，包含两端。
- 默认 `--sampling weighted` 先在指定区间按 9B 分数和温度计算概率，再做 top-p 截断。可用 `--temperature 1.6` 降低概率差距。温度必须为正，默认 1。
- `--sampling uniform` 让保留项等概率。`--randomness 0.2` 将最终分布混合为 80% 模型权重与 20% 均匀权重。默认 0 仍按模型概率抽样。
- `--sampling-scope cue`（默认）控制整个引子，`cue_start` 仅调整首个词元，`output` 控制后续创作，`all` 控制全部生成步骤。若想避开常见开头又保持后续通顺，可选 `cue_start`。后两种模式会关闭联想词首步记忆偏置。
- `-n` 是候选预算，取 1 至 12。去重和筛选后数量可能减少。视觉模式只返回首个通过的方向。`--seed` 便于在相同设备、模型和批次下重放。

## 运行条件与核验

首次配置时用装有 CUDA 版 PyTorch 的 Python 环境安装 `requirements.txt`。检查本地模型目录或相应环境变量。需要下载时，`python scripts/fetch_models.py --source hf` 或 `--source ms` 可获取生成所需文件。正常推理仅访问本地模型。

- 默认 `models/base` 放 Qwen3.5-9B-Base，`models/adapter` 放 Clinamen v1 LoRA。可用 `CLINAMEN_BASE`、`CLINAMEN_ADAPTER` 指定路径。`--adapter base` 可单独运行底模。
- `CLINAMEN_DEVICE` 默认 `cuda:0`。`CLINAMEN_PYTHON` 可指定推理解释器的完整路径。慢速设备可调高 `CLINAMEN_TIMEOUT`（秒）。
- 可选文本裁判使用另一个本地 Qwen3.5-9B 对话模型，放在 `models/judge` 或设置 `CLINAMEN_JUDGE_BASE`。默认缺失时跳过，`--judge text` 要求启用，`--no-judge` 禁用。
- 诊断时用 `--diagnostics` 查看 `cue_sampling` 和 `routing`。仅在需要保存输入和候选时使用 `--trace 新文件.json`。模型缺失、候选为空或只有引子时，说明实际结果，不用静态词补足。
- Python 入口为 `import clinamen` 和 `clinamen.generate("主题", medium="idea", top_p=0.9)`。采样参数名把连字符替换为下划线。查看 `result["status"]` 核对实际处理阶段。
