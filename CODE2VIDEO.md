# Code2Video 的模型和验证

## 两个底模各做什么

1. 默认由 Qwen3.5-9B-Base 和 Clinamen v1 LoRA 在有效文本词表中按模型分数抽取引子。不指定题材范围。提词完成后检查与原文的碰撞、重复和禁用项，释放这个底模。
2. Qwen3.5-9B 加载 art，先给出画法与颜色分工，再把同一画法应用到各镜的动作和收尾。复核时暂时关闭 LoRA。自动提词下的两组线性读出层分别检查引子专属部件是否被沿用，以及哪些候选值得人工再看一次。后者只提示，不淘汰。
3. `--controls` 请求 bind 预测一项动作量、一项可见属性及五点曲线。模型不替调用者决定物理单位或像素范围。无效曲线保留为空。锁定已有画风会跳过提词。只想从既有镜头获得曲线时，也可单独调用 `bind_controls`。
4. 编程模型、创作 Agent 或作者将这些建议实现到绘制代码中。表面上的图案可使用分片映射，复杂角色、动作、光影和布景由作者实现。程序输出逐帧播放器、同姿态对照和视频。只运行 9B 模型不会生成 MP4。

发布包中的模型配置采用可移植的底模名称。训练时使用的提示模板改为包内相对导入，内容和指令保留。发布版本的文件长度和哈希可在 [code2video.json](skills/clinamen/scripts/clinamen_runtime/code2video.json) 和 [下载脚本](skills/clinamen/scripts/fetch_models.py) 中复核。模型实例留在本机。使用外部 API 时，由宿主决定传递哪些指令、原文和画面。

## 使用动作量

~~~python
import clinamen

job = clinamen.generate(
    "一张纸被风掀起", medium="code2video",
    shots=["纸片转身落在窗沿"], controls=True,
    top_p=0.9, n=4, seed=55021,
)
for proposal in job["directions"]:
    print(proposal["index"], proposal["style"])
    for shot in proposal["shots"]:
        print(shot["motion"], shot.get("control"))
~~~

~~~python
sample = {
    "scene": "蝴蝶由合翅到展翅",
    "drawing": "翅缘用一道金线勾边",
    "motion": "展开前四分之一金线保持原宽，随后越开越细",
    "driver": "翅膀夹角", "parameter": "金线宽度", "trend": "down",
}
out = clinamen.bind_controls([sample], style="金线勾边")
if out["controls"][0] is not None:
    width_px = clinamen.control_value(out["controls"][0], 0.375, 1, 11)
    print(width_px)
~~~

五个结点分别对应动作量的 0、0.25、0.5、0.75 和 1。若蝴蝶合翅，夹角从大变小，画法应沿同一条曲线反向走。除非动作匀速进行，否则不能把进度条时间直接当作夹角。核对方向、单位、范围和自定的延迟。优先使用原文约束，避免把来源物件误画进场景。

## 权重与本机评测

底模保持冻结。两组新增适配器都是秩 8、alpha 16，在两张 20 GB 的 RTX 3080 上训练。美术与动作分支使用 688 条监督样本，训练三轮，选第二轮。控制分支使用 377 条样本，训练四轮，选第二轮。生成端和控制端不能互换权重。这里发布的是推理与制作工具，训练数据、优化器和训练时的模型副本未打包。

| 在同一指令底模上做的文本检查 | 原生指令模型 | 开启对应适配器 |
| --- | ---: | ---: |
| 首轮画风及其应用同时通过格式和基本规则，96 次 | 59 | 86 |
| 同一画风换到不同场景，画法和动作都命中检查条件，192 次 | 115 | 166 |
| 24 对相反控制要求中，两个方向都命中 | 19 | 22 |

这些是开发期的自编检查。192 次涵盖 12 个场景、8 种画风和两种收尾，其中一部分为首轮检查后补测。控制题已明确给出量名和方向，按名称、数值方向和总变化至少 15 点判断。控制分支仍在火苗偏转和搅动汤面两题上给出相反方向。统计反映文本与指令的匹配，不能据此推断画面美观、物理正确或观众偏好。

## 运行条件和复查

- 完整推理需要两个不同的底模，下载脚本按文件大小和 SHA-256 检查。已有底模可通过 README 中的环境变量指定。只装适配器可加 `--adapter-only`。只用其中一个底模时，仍可运行对应的阶段或离线示例。
- 生成与渲染可使用不同 Python。设置 `CLINAMEN_PYTHON` 选择推理解释器，`CLINAMEN_DEVICE` 选择显卡，`CLINAMEN_C2V_TIMEOUT` 以秒调整模型进程超时。GPU 测试使用单张 20 GB 卡，避免同时加载其他大模型。
- 运行 `python -m unittest discover -s tests` 可离线检查接口。运行 [两个示例](examples/render.py) 额外验证真实浏览器像素和编码。图案数量和贴合检查只适合轮廓可测的画面。遮挡、相连的图案和低对比度需要看图复查。
- 使用外部编程模型时先看[调用说明](skills/clinamen/references/film-api.md)。模型回复可以用 `stage` 暂存。不要把陌生脚本当成已审查代码，离线浏览器本身也不能提供完整的隔离。
