# 同一辆电车，三种画法

> 雨停了，一辆电车穿过长满绣球花的坡道。

![电车的三个同步版本，依次为折纸、灯格和气泡](three.webp)

这是第二题的加映。主片两边的作品都保留原貌。这里由同一位创作 Agent 从 [同一批候选](../02/B/options.json) 再选三个方向，共用轨道方程、车厢、机位和 300 帧时间轴。每支 1440 × 1440、30 fps、10 秒。预览取左右相同的帧号，8 fps。

| 引子 | 画面里的具体变化 | 模型输出 | 实现 |
| --- | --- | --- | --- |
| 纸刀 | 花瓣沿中线折成明暗两半，车身下方的黑色折边随轨道变陡而收窄 | [纸片折刃](paper/selected.json) | [白纸坡道](paper/scene.js) |
| 城市 | 窗下有一排米字格，轮轴相位决定柠黄交点亮到哪一格 | [米字格骨架](grid/selected.json) | [湖蓝经纬](grid/scene.js) |
| 气球 | 花、云和屋顶由浮泡拼成。车体受压时，侧面气室的反光唇边向内凹 | [浮泡拼贴](bubble/selected.json) | [水泡花房](bubble/scene.js) |

三个 scene.js 除了入口的 variant 编号，绘制逻辑一致。颜色与控制点保存在各自的 film.json。试试固定一帧，切换「绘制量最小」和「绘制量最大」。这个操作会单独改变车窗下的纹样，其他部分保持在同一时刻。配色和整个场景的材质差异要在三个工程之间比较。

在仓库根目录运行以下命令。首次安装见 [重绘说明](../README.md#重绘)。

~~~sh
python examples/six-pairs/redraw.py paper out/paper --check
python examples/six-pairs/redraw.py grid out/grid --check
python examples/six-pairs/redraw.py bubble out/bubble --check
~~~
