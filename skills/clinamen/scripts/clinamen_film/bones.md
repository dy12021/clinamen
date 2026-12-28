多段关节的两个端点和两段长度已知，可以用 const part=C.joint([x0,y0],[x1,y1],lengthA,lengthB,1)。part.corner 是中间关节，part.end 是真实末端，都以 [x,y] 返回。目标超出范围则自动伸到最大长度，最后一个参数可用 -1 选择另一弯曲方向。
沿曲线移动或排布细节时可以用 const guide=C.track([[x0,y0],[x1,y1],[x2,y2],...]); const p=guide.at(进度,法线偏移像素数); 得到 p.x、p.y、p.angle 和该处沿弧长的切线、法线。每次都用同一局部坐标种子以避免闪动。
