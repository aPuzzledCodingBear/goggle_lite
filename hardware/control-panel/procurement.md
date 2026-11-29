# 控制面板 PCB · 采购初稿

当前用于买样和工艺预审的料号、焊盘及板件规格见 [A0.1 规格](prototype-a0/README.md)。母座样件按一套盒子买 **2 只 SSW-106-02-F-S-RA** 和 **1 只 SSW-120-01-T-D**，先做断电插合检查。[六位直角母座](https://www.samtec.com/zh/products/ssw-106-02-f-s-ra) · [Pi 40 针直插母座](https://www.samtec.com/zh/products/ssw-120-01-t-d)

数量按一套盒子。下表可用于准备样品和询价，板厂下单、EC11 母座和固定件按最终配合图确认。

| 件 | 数量 | 型号或下单条件 |
|---|---:|---|
| 控制板与 Pi 转接板 | 各 1 块 | 预计两层 FR-4，1.6 mm、1 oz。分别询价，按最终制造包下单。 |
| 8 芯直插板端座 | 2 个 | JST `B08B-PASK-1`，PA 系列 2.00 mm，顶插带锁扣，两板各一。`-1` 带定位柱，封装须含对应的定位孔。订货时核对供应商无铅后缀与原厂图。 |
| 8 芯线端壳 | 2 个 | JST `PAP-08V-S`。成品线束已包含时无需另购。 |
| 线端压接端子 | 16 个 | JST `SPHD-002T-P0.5`，线束厂家配 AWG26 多股线，绝缘外径在端子规定范围内。按成品线束采购时由厂家供料。 |
| 8 芯成品线束 | 1 条 | 两端各一只 `PAP-08V-S`，16 个同系列压接端子，全部同号直通。首版询价长度约 120 mm，按实物走线及开盖余量确认成品长度。标记两端 1 号及线序。优先委托压接成品。 |
| Pi 40 针母座 | 1 个 | 候选 Samtec `SSW-120-01-T-D`，2×20、2.54 mm、直插。检查 Pi 已装排针外露长度与转接板装配高度后再冻结。 |
| EC11 模块 | 2 块 | 沿用现有野火 `EBF410448V1R0`，复核第二块的板号与接口。现有模块公针不需要更换。 |
| EC11 对插母座 | 2 个 | 候选 Samtec `SSW-106-02-F-S-RA`，单排 6 位、2.54 mm、直角直插。针距、可插合长度、针截面与接触中心高度需要同版尺寸图或实测。 |
| 常开返回键 | 1 个 | 复用台架件优先，测两组端子通断、针脚孔位及键帽高度。新料候选为 C&K `PTS645SL50-2 LFS`（Littelfuse `Y97HT21A1FAFP`），直插常开，高 5.0 mm。厂商系列标示最低触点负载 10 µA / 1 V，实际应核对上拉电流及封装图，再定装配孔、帽盖和端子方向。 |
| 固定及导向件 | 1 套 | Pi 定位件、面板承力支架、轴套螺母或模块固定件、绝缘隔柱、螺丝和线束限位件。最终配合图给出尺寸和用量。 |
| Pi、CCPA、OTG 线、充电宝和 HDMI 线 | 各 1 | 沿用现有件。 |

[JST PA 系列及部件图](https://www.jst-mfg.com/product/index.php?lang=2&series=189) · [JST 线径和配对资料](https://www.jst-mfg.com/product/pdf/eng/ePA-F.pdf) · [Samtec 40 针母座](https://www.samtec.com/products/ssw-120-01-t-d) · [Samtec 6 芯直角母座](https://www.samtec.com/products/ssw-106-02-f-s-ra) · [C&K PTS645 订货与封装](https://www.littelfuse.com/assetdocs/littelfuse-ck-tactile-pts645-series-datasheet?assetguid=d58fc8a8-f6e1-4527-ab68-27635e632e39)

板厂工艺候选是 JLCPCB 标准双层 FR-4、1.6 mm、1 oz、常规铣外形。参考工艺为板厚 ±10%、常规铣边 ±0.20 mm、通孔成品孔 +0.13/−0.08 mm。初版设计目标为最小线宽／间距 0.25/0.25 mm、镀孔环宽至少 0.25 mm、铜距板边至少 0.30 mm、钻孔边距外形至少 0.50 mm。孔径按具体器件的尺寸范围与板厂公差核对，落板后将工艺限制写入 KiCad 并复验。价格及库存尚未确认。[JLCPCB 刚性板工艺](https://jlcpcb.com/capabilities/pcb-capabilities/)
