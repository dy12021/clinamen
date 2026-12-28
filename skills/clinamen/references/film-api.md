# 给 API 调用方的制作说明

用户可以只写一句文案。接收文案的 Agent 决定哪些动作需要单独的镜头，复用已给的画风或调用 Clinamen 自己选择。明确用户说过的和创作端补的细节。普通美术决定无需用户逐条确认。下游模型是否能读文件、运行代码或看图，决定由谁执行每一步。

## 有工具的模型

先按 [文案到成片](film.md) 接手工作。直接读工程的 HANDOFF.md，执行本机命令，自己看图。不同工具链可以使用同样的工作要求。画几何和贴图时沿用原有框架，按镜头暂停、关掉局部技法并比较强弱。不要为了使用这套检查替换用户指定的工具。

## 只有消息接口的模型

宿主把请求交给它有权使用的模型。单独的文本或图片接口本身不会读取本机 Skill。先从技能目录建工程。重复使用模型方向时可加载已有 JSON。带代码执行、联网或上传的操作不交给画风模型。

~~~powershell
python -B -X utf8 scripts/film.py start work/demo --brief "用户原文"
python -B -X utf8 scripts/film.py packet work/demo --phase motion --out work/demo/motion-request.json
~~~

- 命令行只准备本机文件。默认格式有 instructions、text、images。第一项为制作指令，第二项作为普通任务资料，第三项是图像列表。传 `--provider responses --model 模型名` 或 `--provider messages --model 模型名` 可得到对应调用体，`--limit` 设置输出上限。示例中的模型名由宿主填入已授权的实际模型。请保护带有原文、代码或画面的请求文件。
- 只需一次消息时，用 `packet 工程 --phase full`。默认 full。将回复正文或 SDK 返回的原始 JSON 保存后用 `stage 工程 回复文件`。回复有两个区块，分别交回参数和绘制代码。跨镜头复杂或经常丢字段时，优先分步。
- 分步先用 `packet 工程 --phase motion`。这次不提供风格词，专门还原对象运动。对照文案检查起始、转折和完成姿势。再用 `packet 工程 --phase plan --study 运动回复`。核实其中公式、单位、遮挡、画面可读性和结束状态，再用 `packet 工程 --phase draw --layout 方案回复 --study 运动回复`。draw 只返回绘制代码。使用 `stage 工程 绘制回复 --layout 方案回复` 检查并暂存。常用的几何说明随 draw 发送，支持用 `--geometry sheets`、`--geometry bones` 或 `--geometry native` 精简。
- 活动的面承载图样时，用 `packet 工程 --phase sheet --study 运动回复` 直接索取图案、取色和材料的 JSON。使用 `stage 工程 回复文件 --sheet`。宿主采用已审阅的表面绘制程序，回复作为数据参与计算，支持共轴、平行开合和弯曲。没有内置题材或色卡。多层角色表演、复杂字体排版、立体场景仍应由作者编写专有画法。
- 每轮只暂存到 `incoming/候选编号`。核对当前源码和变动后用 `accept 工程 候选编号`。这会保存前一版文件到 `history` 并更新两个工作文件。接纳本身不执行回复。拒绝来历不明的可执行代码、联网脚本、动态执行与隐式外部依赖。离线浏览器不能替代对代码的信任审查。
- 运行 `proof 工程`。从实图中判断哪里偏离文案。用 `packet 工程 --phase critic` 给可看图的模型复核，它会收到文案和对照图。用 `packet 工程 --review --phase draw --feedback "具体画面问题"` 将已有程序和像素证据一起提交返修。收到新绘制回复后用 `stage 工程 回复文件 --draw-only`。若要连同分镜一起重做，改为 full。分片表面返修用 sheet。文本接口可加 `--text-only`，图片不会随请求发送，仍须由能看图的创作端复核。如果绘制中断，返修请求会改用本版错误信息与源码，不附过期图片。若尚未运行检查，则先进行本机 proof。
- 检查通过后 `render 工程`。审阅解码画面和音轨。只有实际交付的视频才算成片。所有命令的完整前缀均为 `python -B -X utf8 scripts/film.py`。用 `--out` 写请求时使用新文件名防止覆盖。

## 在已接入的应用里调用

把本技能的 scripts 目录加入应用的 Python 导入路径。已完成建工程和方向选择时直接调用 propose。传入已授权的客户端才会调用对应服务。下面的函数不读取密钥。由应用管理客户端、模型名、费用和出站权限。

~~~python
from clinamen_film import start, choose, propose, packet, stage, accept
from clinamen_film.render import run

def begin(job, brief, beats=None, **sampling):
    # 已有方案可以传 plan=文件名 和 choice=编号，也可用 provided_style=画风文本
    return start(job, brief, beats=beats, **sampling)

def draft_with_openai(job, client, model):
    return propose(job, client.responses.create, provider="responses",
                   model=model, mode="split")

def draft_with_claude(job, client, model):
    return propose(job, client.messages.create, provider="messages",
                   model=model, mode="split")

def preview_reviewed(job, reviewed_candidate_id):
    accept(job, reviewed_candidate_id)
    return run(job, "proof")

def repair_after_review(job, authorized_create, provider, model, findings):
    return propose(job, authorized_create, provider=provider, model=model,
                   mode="redraw", feedback=findings, images=True)
~~~

mode 支持 full（单次）、split（运动、分镜、绘制）、sheet（运动、表面数据）、redraw（只改绘制）、repair（连分镜一起改）和 repaint（修订表面数据）。分步调用默认包含一次独立的运动分析。返修时 images=True 会先做一次看图复核。images=False 仅发送文本反馈和数值。首轮使用 split 时通常需要三次模型请求，sheet 需要两次，full 需要一次。若需要逐步审阅模型中间回复，按上面的 packet、stage 分开调用。自有模型可传 `provider="neutral"` 和接收 instructions、text、images 三个关键字参数的函数。回复应是完整字符串或可读的接口对象。

## 保留已经确认过的设计

对于分片绘制的工程，使用 `python -B -X utf8 scripts/film.py material 工程 --out 复用材料.json`，或在 Python 中调用 `clinamen_film.material(工程)`。导出当前已用的色值、形状、动作、图案计数、剧情事件检查和本地备注。与原方向及同一组镜头搭配时在新目录用 `stage 新工程 复用材料.json --sheet` 导入。换文案、构图或画幅时，先核对检查框、阈值和检查时间是否仍适用。若要原样保留全部时长分配、自定义的程序和控制曲线，请复制完整工程。只复用首轮模型回复会漏掉创作端后来加的要求。

使用 repaint 返修时，接收端能看到当前材料设计、图案数量和事件检查，不会收到本地 notes 备注。已有数量、承载范围和剧情检查在暂存时会自动继承。若模型明确要求删改这些已确认的检查，暂存会返回错误。需要改验收标准时，按文案在本机核实后手工修改 film.json 并重新 proof。

## 核验有无特定的可见变化

- 若控制只能作用于某一物体，让绘制代码在真实的绘制坐标下调用 `f.target(path)`，并在当前镜头里指定 `probe.contained=true`。检查器会对承载面轮廓和整幅像素变化做比对。关掉画法、从弱到强分别检测。允许一像素抗锯齿边缘，若越界同时超过两个像素和有效变化的 1%，该镜头失败。必须把目标形状从实际几何导出。禁止用整张画布掩盖错位。溅水、投影和光晕本就可能越界，需要按物理承载范围划定边界。
- 带有图案的表面数据可在每镜加 `"verify":{"at":0.98,"kind":"crests","count":3}`。crests 用于上边界的分离高峰，islands 用于互不接触的单独图形。检查器在同一姿势分别绘制有图案和无图案的画面，输出 `review/pattern-01.png`。对于图形连在一起、严重遮挡或颜色相近的情况会有误报。复杂叙事和文字内容仍需看实际画面。
- 主体在某个时刻出现、被遮挡或停止运动时，使用每镜的 milestones。不要为通过检查改掉剧情、夸大实际能力或取消控制。

## 参考实现与范围

本机代码独立编写。对照了 [HyperFrames 的美术方向](https://github.com/heygen-com/hyperframes/blob/main/skills/hyperframes/references/look.md)、[成片复核](https://github.com/heygen-com/hyperframes/blob/main/skills/hyperframes/references/review.md)、[Remotion 的时序组织](https://github.com/remotion-dev/skills/blob/main/skills/remotion-markup/sequencing.md) 和 [demo-director](https://github.com/precious112/demo-director) 的制作流程。适配后保留 Clinamen 的开放式采样和本地工作方式，不需要第三方动画服务。接口形状可参阅 [OpenAI 文本指令](https://developers.openai.com/api/docs/guides/text/)、[图片输入](https://developers.openai.com/api/docs/guides/images-vision/)、[Claude 消息](https://platform.claude.com/docs/en/api/messages/create) 和 [Claude 图片输入](https://platform.claude.com/docs/en/build-with-claude/vision)。
