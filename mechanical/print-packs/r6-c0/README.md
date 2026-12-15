# Goggle Lite · R6 帽檐显示头＋C0 控制盒

## 哪些是原版
- 白红头戴件是公开仓库 **2423a4c / mechanical/ol23/cap-clip-r6** 的八个 STL，几何没有改。这里只改分色。右眼帽檐版，没有头箍。
- 查过 GitHub 历史、Mac 的 Codex 工程、联合 P3 验收文件及四份旧交付 ZIP。控制盒留存的是 [P3 爆炸示意图](https://github.com/aPuzzledCodingBear/goggle_lite/blob/2423a4c/mechanical/previews/control-box-exploded.svg)、[1:1 纸样](https://github.com/aPuzzledCodingBear/goggle_lite/blob/2423a4c/mechanical/hardware-fit-trial.svg) 和设计说明，不是原版 STL。P3 的 OL23 打印 ZIP 也都没有控制盒打印件。
- 黑色 C0 是按旧 P3 输入**重建的台架试装版**，不是恢复的旧 STL。保留 Pi Zero 2 W、两块 PCB、双 EC11、独立返回键、整面板可拆；CCPA 和成品充电宝均外接。纸样 94×44 mm 只是面板视图的对位框，不是外壳；A0.1 面板裸板 86×48 mm。C0 外壳名义 102×54 mm，含面板高 35.2、不含旋钮。

## 配色和使用
- [下载整包（STL、3MF、源码和预览）](Goggle-Lite-R6-C0.zip)。
- 白色：显示头主壳和排线盖、PCB 托、C 夹和压片。红色：HDMI 开窗盖、可调快插件、光机外侧挡片。控制盒的上下壳、旋钮、返回键帽都用黑色。
- STL 不存颜色，按目录分组；两个 3MF 只提供配色、单位和粗排布，**不是切片后的工程**，没有 AMS 槽位、打印机和支撑设置。Bambu Studio 若不继承颜色，按文件夹选色即可，不需要 AMS。
- 控制盒有共用 I/O 通槽，不声称三条真实线能同时插合。模型检查了上盖、旋钮/键帽、Pi 和两板外包络以及名义 I/O 预留。板卡实际固定、轴套和按压行程、三个真插头和自然线弯未验证。C0 的 PCB 高度是占位，不要把带电板直接装进首件试打壳。
- R6 帽檐夹同样没有实打或佩戴验证。先试夹持和调角，不装真光机上头。控制盒 CAD 源文件在 04-Source。
