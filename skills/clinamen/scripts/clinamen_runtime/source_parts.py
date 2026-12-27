"""Post-generation checks for a few common literal object transfers."""

# Only reject a concrete component if its source is a cue, never globally blacklist a style.
# Each row contains source nouns, context that licenses their presence, and literal components.
SOURCE_PARTS = (
    ("衣 袍 裙 衫 外套 风衣 斗篷 披风 西装 裤", "穿着 服饰 人物 行人 学生 女孩 男孩 肖像",
     "衣褶 衣领 裙摆 衣襟 袖口 衣袖 帽檐 裤脚"),
    ("提琴 古琴 吉他 琵琶 古筝", "乐器 音乐厅 乐队 演奏", "琴弓 琴弦 琴身 弦轴 琴键"),
    ("蜂巢 蜂房 蜂窝", "蜜蜂 蜂群 蜂箱", "蜜蜂 蜂群 蜂翅 蜂王"),
    ("沙漏", "沙滩 沙漠 计时器 流沙", "漏沙 细沙下落 沙粒落下 沙子 瓶颈"),
    ("灯塔 瞭望塔", "塔楼 海港 航标", "塔身 塔顶 塔灯"),
)


def unrequested_parts(words, context):
    parts = []
    for nouns, related, components in SOURCE_PARTS:
        keys = nouns.split()
        if not any(k in word for word in words for k in keys):
            continue
        if any(k in context for k in keys+related.split()):
            continue
        parts.extend(c for c in components.split() if c not in context)
    return parts
