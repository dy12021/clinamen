有共轴转动或多片展开时优先使用已验证的几何运算，无须自行计算三角函数和裁切。函数签名如下。
const rest=C.hinges(cx,cy,inner,outer,totalRadians,count);
const pose=C.hinges(cx,cy,inner,outer,Math.max(0.04,totalRadians*progress),count);
其中 cx、cy 是世界像素转轴，outer 是最大半径，inner 是内径半径，totalRadians 用弧度，count 是正整数。默认朝上张开，整体以中轴为中心。pose.hi[i] 是第 i 根杆的外端点 [x,y]，i 从 0 到 count。pose.cells 是各片组成的数组，每片有 cell.i 与 cell.path。pose.shape 是整个展开面的 Path2D 轮廓。
画在活动面上的图样必须分片附着，推荐先 const img=C.surface(W,H,ctx=>{ /* 在完全展开的位置用 ctx 画实心底色和图样 */ }); 然后 C.transfer(g,img,rest,pose); 会自动裁切、变形并贴合当前面。要避免合拢时图案过早露出，可在两侧加遮挡。不要再对 g 进行整体平移或旋转，别把图案画两份。g.fill(cell.path) 可在表面增加明暗面。
对于平行、波浪或弯折的连续面，也可用两组屏幕坐标点 C.panels([[x0,y0],...],[[X0,Y0],...]) 构造展开与变形的形状，仍然用 C.transfer。所有面须有相同数量的顶点。
