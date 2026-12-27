import re


def forbidden(avoid):
    return [x.lower() for x in re.split(r"[,，、/;；\s]+",avoid) if x]

def tidy(line,avoid,blocked):
    bad=forbidden(avoid)+[w.lower() for w in blocked]
    tags=[]
    for part in re.split(r"[,，、|｜;；\n]",line):
        part=part.strip(" 。#-•")
        if not 2<=len(part)<=19 or part in tags or any(w in part.lower() for w in bad):
            continue
        if re.search(r"镜头|运镜|转场|时间|逐渐|缓慢|移动|动画时|平移|旋转|[秒帧]|淡入|淡出|运动|缓动|首尾|推近|镜位|循环|跟拍|摇镜|长焦|短焦|变焦|焦距|机位|推拉|分镜|剧情|开场|结尾|随后|过渡到|切换|切至|拉远|摇移|时长|故事板|[：:{}=\x60<>]|fps|shader|camera|pan\b|zoom|timeline|duration|keyframe|transition|https?|\b\d+(\.\d+)?\s*(s|ms|sec|seconds?)\b|dolly|cut to|fade (in|out)|storyboard|render\(|^#?include|代码|参数|添加|加入|跟随|从左到右|先.{0,6}再",part,re.I):
            continue
        tags.append(part)
    return tags[:9]
