# 两板 KiCad 布局试摆

- [控制面板布局](panel-placement.kicad_pcb) 从旋钮侧看，两只六位直角母座放在载板反面，1–6 号从左到右。用 94 × 44 mm 面板对位。通用母座候选把载板底边放到面板基准以下 51 mm，超出面板 7 mm。这个差值用于检查实物母座的插合方向、安装面高度和实际长度。
- [Pi 转接布局](pi-adapter-placement.kicad_pcb) 用 56 × 18 mm 纸样，40 针母座位于转接板反面。从 PCB 上面看的 1–40 号焊盘坐标与 KiCad Raspberry Pi uHAT 模板的相对坐标一致。板边、立柱和防错导向以实插后的位置为准。

在 KiCad 中打开板文件可编辑。User.Drawings 上的线框用来试摆。J1 是 2.00 mm 针距占位，定位柱孔和正式钻孔待核准。六位直角母座和返回键也用候选封装。两板均未走线，生产板框需等试配后定版。

从 [接口数据](../interface.json) 重建试摆板时，使用带 `pcbnew` 模块的 KiCad Python 3.9 和随 KiCad 10.0.8 安装的封装库。

```sh
python3 tools/make_layout_trial.py --footprints /path/to/kicad/footprints --output layout-trial
```

两板从当前原理图导出的 XML 逐焊盘比对结果为 24/24 和 48/48。没有连接的焊盘保持无网络，包含 Pi 的 5 V 物理针脚 2 和 4。
