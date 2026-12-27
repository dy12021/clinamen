"""Clinamen v1 prompt boundaries, shared by fitting and generation."""
import re

VERSION = "clinamen-v1"
VISUAL = ("image", "coding2video")


def clean(s, size=200):
    return " ".join(s.replace("<|", "").split())[:size]


def context(topic, style="", avoid=""):
    if isinstance(avoid, list):
        avoid = "，".join(avoid)
    return clean(topic) + ("；指定" + clean(style, 80) if style else "") + (
        "；排除" + clean(avoid, 100) if avoid else "")


def make_prompt(task, topic, cue="", attribute="", style="", avoid="", medium=None, **unused):
    brief = context(topic, style, avoid)
    if task == "idea":
        return (f"任务：跨领域·机制\n主题：{brief}\n引子：{clean(cue, 60)}\n"
                "联想词｜具体用法：\n")
    if task == "attribute":
        if medium not in VISUAL:
            raise ValueError("attribute requires medium")
        domain = "平面形状、线条或明暗" if medium == "coding2video" else "质感、色彩或构图"
        return (f"只写一句可迁移到{domain}的短属性。不要照搬引子中的物品。\n"
                "主题：秋日山径。引子：鱼鳞。属性：近处纹片密叠，远处轮廓渐淡\n"
                "主题：深空研究。引子：唱片。属性：细密圆弧由内向外展开\n"
                f"主题：{brief}。引子：{clean(cue, 60)}。属性：")
    if task not in VISUAL or not attribute:
        raise ValueError("expected a visual task with an attribute")
    domain = "代码视频的静态美术，侧重色块、几何、纹理、明暗" if task == "coding2video" else "绘画，侧重材料、笔触、光色"
    return (f"为{domain}拟画风词。将属性落在已有主体上，不添加道具。只给一行5至9个逗号分隔的视觉词组。\n"
            "主题：秋日山径。属性：层叠边界。画风词：彩铅叠染，木版刀痕，土黄与松绿，山脊分层叠边，远层淡化\n"
            "主题：深空研究。属性：同心纹理。画风词：图谱线描，墨蓝底银白线，细密同心弧纹，冷白边光，疏朗负形\n"
            f"主题：{brief}。属性：{clean(attribute, 60)}。画风词：")


def encode(row, tokenizer):
    """The training loop applies CE directly to these already aligned labels."""
    prompt = make_prompt(**row)
    answer = row["target"]
    if not answer or re.search(r"[\r\n]|<\|", answer):
        raise ValueError(f"Invalid target in {row['id']}")
    x, y = (tokenizer.encode(z, add_special_tokens=False) for z in (prompt, answer))
    if not x or not y or tokenizer.decode(y) != answer:
        raise ValueError(f"Cannot round-trip {row['id']}")
    return x+y, [-100]*(len(x)-1)+y+[tokenizer.eos_token_id]
