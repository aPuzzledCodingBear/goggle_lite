# A0.1 控制面板与 Pi 转接板

**状态为板厂工艺预审。** 两板完成布线和 KiCad 电气检查。正式放行前需完成末尾的实物配合检查。其中 86 × 48 mm 是面板 PCB 外形，94 × 44 mm 是控制面板正面的试摆外框。

## 裸板规格

| 项目 | 控制面板 PCB | Pi 转接 PCB |
|---|---:|---:|
| 当前铣边外形 | 86.00 × 48.00 mm | 56.00 × 18.00 mm |
| 叠层 | 双层 FR-4，成品板厚 1.60 mm，双面 1 oz | 同左 |
| 表面处理与颜色 | 首件按无铅 HASL、绿阻焊、白丝印询价 | 同左 |
| 走线和线距 | 实际线宽 0.30 mm，DRC 最小线宽/铜间距 0.25/0.25 mm | 同左 |
| 镀铜环宽与板边 | 名义环宽 ≥0.25 mm，铜到板边 ≥0.30 mm，孔边到板边 ≥0.50 mm | 同左 |
| Excellon 孔径及数量 | Ø0.80 PTH ×8，Ø1.00 PTH ×4，Ø1.05 PTH ×12，Ø1.15 NPTH ×1 | Ø0.80 PTH ×8，Ø1.05 PTH ×40，Ø1.15 NPTH ×1 |
| 其他 | 常规铣外形，两个板件分别下单，无过孔。定位柱孔为 NPTH。 | 同左 |

Gerber 和钻孔采用同一绝对原点和毫米单位。默认常规铣边公差 ±0.20 mm、1.60 mm 板厚公差 ±10%，通孔孔径公差 +0.13/−0.08 mm，孔位公差 ±0.075 mm。JST 参考安装图给出的端子孔为 Ø0.70 至 0.80 mm、定位孔为 Ø1.10 至 1.20 mm、孔距公差 ±0.05 mm。向板厂核对成品孔及定位柱配合，尤其要核对常规公差和器件图的差异。候选钻孔按成品孔标注。 [JLCPCB 工艺能力](https://jlcpcb.com/capabilities/pcb-capabilities/) · [JST PA 封装图](https://www.jst.com/wp-content/uploads/2021/01/ePA-F-1.pdf)

## 电气要求

- 面板电源只有 **Pi 物理 1 脚的 3.3 V**，参考地为物理 9 脚。GPIO 均为输入，闭合接地，打开由 Pi 内部上拉。Pi 物理 2 和 4 的 5 V 焊盘均为独立悬空网络。Pi 本机和外接 CCPA 的 USB 供电走原来的 USB 线路。
- RP3A0 厂家数据为低电平门限 0.9 V（最大）、高电平门限 1.6 V（启用滞回时最小）、内部上拉 50–65 kΩ、输入漏电最大量级 5 μA、输入电容典型 5 pF。仿真采用更保守的低 ≤0.8 V、高 ≥2.0 V。模型的 3.135–3.465 V 是对 3.3 V 偏差的检查范围。 [Raspberry Pi GPIO 电气规格](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#voltage-specifications)
- 仿真在 64 个参数组合中测到最低稳态高电平 2.810 V、最高稳态低电平 0.0815 V、最慢越过门限 0.183 ms。返回键闭合电流 43.1–74.3 μA。所有六路同时闭合时，模型电源最高约 4.13 mA。台架首件需用万用表量两只 EC11 的实际空闲及操作电流。4.13 mA 是模型结果。
- 下表按两端插头各自的电路号直通。线束不按物理左右镜像接线。每线核对同号导通以及相邻线绝缘。未用触点为两只编码器的 C 以及 Y 的 SW。

| J1 电路号 | 信号 | Pi 物理脚 | BCM | 面板端 |
|---:|---|---:|---:|---|
| 1 | GND | 9 | — | 两模块地、返回键地侧 |
| 2 | X_A | 11 | 17 | X 模块 A |
| 3 | X_B | 13 | 27 | X 模块 B |
| 4 | X_SW | 15 | 22 | X 模块按压确认 |
| 5 | BACK | 16 | 23 | 返回键输入侧 |
| 6 | Y_A | 29 | 5 | Y 模块 A |
| 7 | Y_B | 31 | 6 | Y 模块 B |
| 8 | 3V3 | 1 | — | 两模块 VCC |

从两只 PAP-08V-S 线壳的**插合面**观察，各自以壳上的 1 号标记为起点。板端 J1 的定位柱在 1 号焊盘外侧。将锁扣对准板端座的锁窗，装配后锁扣应扣合。下图按各自电路号作正向显示，线壳的插线端观察方向会镜像。

```text
面板端插合面    1   2   3   4   5   6   7   8
              │   │   │   │   │   │   │   │
Pi 端插合面    1   2   3   4   5   6   7   8
              GND X_A X_B X_SW BACK Y_A Y_B 3V3
```

## 器件与安装

| 位置及数量 | 料号和安装要求 | 厂家规格及验收 |
|---|---|---|
| 两板 J1，各 1 | JST B08B-PASK-1N，PA 系列，2.00 mm、8 位顶插、带定位柱。针 1 为方焊盘。以板上方观察，针 1 朝针 8 为 +X，定位柱在针 1 的 X −1.50、Y +1.70 mm。 | PA 标准型系列额定 3 A（AWG22 测试条件）、250 VAC/DC。本项目用 AWG26，工作为 3.3 V 小信号。[JST PA 规格和定向图](https://www.jst.com/wp-content/uploads/2021/01/ePA-F-1.pdf) |
| 线束，各端 1 壳、8 端子 | JST PAP-08V-S ×2，SPHD-002T-P0.5 ×16。AWG26 多股线，绝缘外径 0.76–1.50 mm，按端子压接。120 mm 为试摆长度，实测开盖余量再锁长度。 | 对插锁扣和针 1 朝向在配线时检查。 |
| 面板 J2/J3，各 1 | Samtec SSW-106-02-F-S-RA，2.54 mm 单排 6 位、直角通孔，壳长 15.75 ±0.25 mm。两只母座装在面板 PCB 背面。从旋钮侧看按插合关系核对 B、C、A、SW、GND、VCC。 | SSW 系列配对基准是 0.635 mm 方针，目录插入深度 3.68–6.35 mm。EC11 裸针实测约 6 mm，仍需确认截面、间隙、叠高及有效接触深度。[Samtec SSW 规格](https://suddendocs.samtec.com/catalog_english/ssw_th.pdf) |
| Pi 转接 J2，1 | Samtec SSW-120-01-T-D，2 × 20、2.54 mm、通孔，壳长 51.31 ±0.25 mm，焊于转接板背面。Pin 1 方焊盘与 Pi 原件对位。 | SSW 与 TSM 组合在双针通电测试下额定 4.7 A/针、系列 465 VAC/655 VDC。本用途只传输 3.3 V 和输入信号。SSW 双排参考孔 Ø1.04，本版暂取 Ø1.05。[双排厂家孔位](https://suddendocs.samtec.com/prints/ssw-d.pdf) · [Samtec 壳体尺寸图](https://suddendocs.samtec.com/prints/ssw-1xx-xx-xxx-x-xx-xxx-xx-mkt.pdf) |
| 面板 SW1，1 | C&K PTS645SL50-2 LFS，直插常开，6 × 6 mm。执行帽顶距 PCB 的标称高度为 5 mm，收料时复核。焊盘矩阵 6.50 × 4.50 mm。器件图 1/2 共触点映射 PCB 1/3 为 BACK，3/4 映射 PCB 2/4 为 GND。 | 系列触点额定 50 mA@12 VDC，最低 10 μA@1 VDC，初始接触电阻 ≤100 mΩ。实际按钮到手后先量通断及帽盖行程。[C&K PTS645 规格](https://www.littelfuse.com/assetdocs/littelfuse-ck-tactile-pts645-series-datasheet?assetguid=d58fc8a8-f6e1-4527-ab68-27635e632e39) |
| EC11，2 | 沿用野火 EBF410448V1R0。模块单独由轴套或托架承力，母座只传电。 | 确认两块同型号并在 3.3 V 台架上复测。厂商模块内部电阻、电容与负载值仍待实物核查。[原厂接口说明](https://doc.embedfire.com/linux/rk356x/expansion_board/zh/latest/doc/chapter3/ec11.html) |

## 首件与放行

1. 先在纸样或等厚样板上匹配实际 EC11、六位母座和 Pi 40 针母座。检查定位柱、母座叠高、旋钮行程、安装承力路径和外壳边界。确认 Pi 导向件能在反向和错列时先于 GPIO 接触挡住。以实际固定方式确定板边及装配孔。
2. 断电检查线束 8/8 对应及相互绝缘、空载板 3.3 V 对地短路、Pi 的 5 V 脚与所有控制网络隔离。然后核对正确定位及三口插拔空间。
3. 插充电宝后测面板 3.3 V、地和实际模块耗流，检查 X 顺/逆、确认、Y 顺/逆、返回各一次。六项应分别触发一次且无额外事件。闭壳经外部 OTG 接 CCPA，先用小屏核对六项，再用 OL23 的 720p60 模式确认等待页进入图标页并复测。

## 复现

使用 KiCad 10.0.8 打开本目录的 PCB 与项目，封装库自带。裸板文件从同目录项目导出。

[打印用 1:1 对位图](fit-1to1.svg) · [仿真假设与结果](simulation.md)

```sh
bash hardware/control-panel/tools/export_a0_preflight.sh /path/to/preflight /path/to/kicad-cli
python3 hardware/control-panel/tools/verify_a0_preflight.py /path/to/preflight
python3 hardware/control-panel/tools/simulate_controls.py --library /path/to/libngspice --output /path/to/simulation.json
```
