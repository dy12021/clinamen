# 两个可离线体验的例子

## 同一字母，两种笔法

![同一字母 C 两种画法](letter.png)

[左边的动画](https://github.com/dy12021/clinamen/releases/download/v3.0.0/Letter-A.mp4) · [右边的动画](https://github.com/dy12021/clinamen/releases/download/v3.0.0/Letter-B.mp4)

两条动画使用同一个字母、相同的轮廓。引子分别是小狗和鸭子。先提炼触感与光色，绘制时只保留绒点回弹和水面折光，主体始终是字母 C。这个例子展示一次选稿，不能据此推出所有引子都能分化。

将两个视频下载到技能目录，按[安装说明](../../USAGE.md)安装 `--vision`。下面的命令读取两段成片，复现视觉头的固定构图比较。重新用 A、B 覆盖这两个文件即可检查自己的同题视频。

~~~sh
python scripts/review_renders.py Letter-A.mp4 Letter-B.mp4 --fixed-layout --trace letters.json
~~~

## 汐湾电车

![电车站点与到站时间](coast.jpg)

下载 [Coast.html](Coast.html) 后用浏览器打开。点击站名、切换方向，或打开漂流瓶留一句话。车站和时刻均为演示设定。漂流瓶内容保存在当前浏览器，无法跨设备投递。页面不依赖服务器。

创意来自等待电车时捡到上一位乘客的信。插画和 Vibe Coding 模型提供画面、布局和交互提示，创作 Agent 编写页面并测试切站。可以从以下简短需求开始另做一版。

~~~sh
python scripts/vibe.py --domain coding --topic "帮我做一个能点选车站、查看到站时间的网页。" --seed 73152 -n 3 --out coast-ideas
~~~

`route.json` 供创作者选择和实现。这里提供的离线页面是完成后的实例。
