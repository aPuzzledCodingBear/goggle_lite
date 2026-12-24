# R14 redesign / T88 head mount + C16 control box — mechanical diagnostic, 2026-12-24

## English

**Status: digital engineering and slicing results only. Not a completed, powered, wearable, or production-ready device.** The earlier [R6 + C0 pack](../../mechanical/print-packs/r6-c0/README.md) remains an historical prototype. No new physical print was started at this checkpoint. The T88/C16 results support only a controlled, unpowered, flat-table, light-hand mechanical fit sample after review.

### Design scope

The V1 architecture remains separate display, compute and energy modules. The right-eye optical engine, its factory static FPC and HDMI driver remain in the same rigid long box, with HDMI pointing downward. The cap-brim mount retains adjustment and removable mechanical retention. The separate controller keeps the existing rotary controls, Back button, and interface layout. This iteration studies ordinary PLA, screwless printed joints, stronger nominal sections and removable supports. It does not replace the electrical or optical validation plan.

Earlier manufacturing exposed difficult support removal and fragile small joints. The redesign reallocates the functions of 18 previously printed instances (17 distinct source geometries) within a 21-source inventory, including four unprinted board-reference parts forming two mutually exclusive A/B pairs. The latest candidate comprises 18 head-module parts and 21 controller parts, for 39 printed components. This is a functional mapping rather than a claim of one-for-one replacement or verified fit. The controller retains its functional base and face, with added captive gates and extended keys. The head module splits the detachable jaw and external locking frame into separately assembled parts.

### Digital and manufacturing evidence

| Check | Observed digital result / limit |
|---|---|
| Same-box reference equipment | 1,620/1,620 unique nominal and ±0.25 mm relative-position cases were clear across two reference PCB envelopes and the common optics/FPC gauges. The actual received components are not measured here. |
| Adjustment motion | 22,599/22,599 sampled combined-angle/tolerance cases clear on the audited geometry; the final local reliefs were material subtractions. This is not a continuous-motion, vibration, or wear qualification. |
| Main axle insertion | 5,520/5,520 sampled insertion cases clear at nominal and specified ±0.25 mm transverse offsets. Greater misalignment remains a sensitivity, not a validated fit. |
| Captive mechanical paths | Sampled jaw, fork, frame and key paths are available; direct escape is obstructed in tested selected directions. Combined disturbance, real deformation, and cover retention remain unverified. |
| C16 controller | 1,068 finite nominal assembly/release checks and 540 sampled reference equipment/interface combinations clear. The new captive gate is no longer freely removable in the tested direct-lift path. Full load distribution and actual material remain unverified. |
| Local strength | Thin-top-lip load sensitivity still has failed bending cases, including the frame-key roof at a modeled 3 N. These are reference engineering screens, not measured allowable loads. Do not treat them as strength certification. |
| Support removal | The large fixed root has external access paths in the sampled clearance model when supports are removed in stages. Support removal force and physical damage are not measured. No forceful removal or use of the lock, pivot or spine as a lever is supported by this checkpoint. |

Final geometry was repacked into three single-colour diagnostic plates and sliced on the P1S profile at 0.20 mm layer height, five walls and 35% sparse infill. The result had no slicer warnings or filament changes on any plate. These are **slicer predictions, not measured physical results**.

| Single-colour plate | Printed objects | Model material (g) | Total material incl. supports (g) | Predicted total time |
|---|---:|---:|---:|---:|
| Black | 11 | 65.3651 | 65.4542 | 2h 06m 55s |
| Gray | 18 | 44.7289 | 46.8827 | 2h 00m 27s |
| Red | 10 | 47.6402 | 48.9312 | 1h 36m 57s |
| **Total** | **39** | **157.7342** | **161.2681** | **5h 44m 19s** |

The minimum separation between model bounding boxes was 18.0 mm (not a proof of support/toolpath separation). The actual slicer accepted the repacked arrangement. No new print has been performed yet.

### Release boundary and next validation

Independent engineering review allowed only an empty, unpowered mechanical sample on a flat table with light manual assembly, without forcing tight fits or applying operational preload. Do not wear, power, or load the sample. Controlled staged support removal and inspection of all joints are prerequisites even for that limited fit test.

The provisional 30 g complete head-borne mass target still has no passing evidence: the head module plastic prediction alone is approximately 21.87 g, before the nominal optical engine, PCB, FPC and supported cables. Actual assembly mass, wearer and eye clearance, optical alignment/readability, component tolerances, PLA behaviour, cable strain relief and release, and electrical/power/thermal behaviour require separate physical validation. None may be inferred from a slicer passing or from a static CAD model. The project remains a modular engineering prototype.

---

## 中文

**状态：只完成数字工程验证及切片，不是完整成品、通电许可或佩戴放行。** [R6 + C0](../../mechanical/print-packs/r6-c0/README.md) 保留为历史原型。本节点尚未开始新的实物打印。T88/C16 只支持经评审后制作无电、平放、轻手装配的受控机械试样。

### 设计范围

V1 仍验证显示、运算与能源模块分离。右眼光机、原厂静态FPC及HDMI驱动板保持在同一刚性长盒，HDMI向下；帽檐安装仍可调节及拆卸。独立控制盒保留既有旋钮、返回键及接口布局。本轮研究普通PLA、免螺丝打印连接、截面加强及可拆支撑，并不替代电气与光学验证。

针对此前打印暴露的支撑难拆及细小连接脆弱问题，原18个打印实例（17种实际打印源几何）在21种源的库存中重新分配功能，其中4件为未打印的板参考件，组成A/B两组互斥的两件套。新候选共39个打印件，头戴18件、控制盒21件。功能映射不是一一替换或实物适配通过的证明。控制盒保留功能性底座和面板，增加防脱门及延长锁键；头戴夹爪和外装锁框可分别组装。

### 数字与制造证据

- 同盒参考设备：两种板参考及公用光机/FPC，名义与±0.25 mm相对位移的1,620/1,620个独立试点无冲突；未测实际收到的电子件尺寸。
- 调节运动：22,599/22,599个有界角度/公差试点无冲突，最终局部让位仅减料；不是连续动态、振动或佩戴认证。
- 主轴插入：名义及指定±0.25 mm横向偏差下5,520/5,520个试点无冲突；更大错位只是敏感性，未放行。
- 夹爪、粗叉、外框和钥匙的选定合法装拆路径有数字证据，试验方向直接脱出受阻；复合扰动、实物变形及护盖保持未验。
- C16 控制盒1,068个名义装拆试点、540个参考设备/接口组合试点无冲突，新挡门在指定直接上抬路径不再自由退出；真实载荷与材料仍未知。
- 受力筛查中若干锁键薄顶唇弯曲工况仍失败，框锁键顶唇在模型3 N载荷下也有失败。不得将参考筛查当作实测允许载荷或结构认证。
- 大根部支撑在分阶段清除的假设下有外部工具通道证据；真实拆除力及损伤未试，不能以根脊、轴或锁件为杠杆。

按P1S配置、0.20 mm层高、5壁、35%稀疏填充进行三盘单色原生切片，三盘均无警告、无换料。这些为**切片预测而非实物耗材或计时**：

| 颜色 | 件数 | 模型耗材(g) | 含支撑耗材(g) | 预测总耗时 |
|---|---:|---:|---:|---:|
| 黑 | 11 | 65.3651 | 65.4542 | 2小时06分55秒 |
| 灰 | 18 | 44.7289 | 46.8827 | 2小时00分27秒 |
| 红 | 10 | 47.6402 | 48.9312 | 1小时36分57秒 |
| **合计** | **39** | **157.7342** | **161.2681** | **5小时44分19秒** |

模型包围框最小间距18.0 mm，不代表支撑及所有工具路径隔离已证明。最终重排已被实际切片器接受，尚未启动实物打印。

### 放行边界和下一步

独立工程评审仅支持受控无电空壳试样：平桌、轻手装配，不力塞、不操作预紧、不承载、不接电、不佩戴。即便试样也须受控分块拆支撑、检查层裂和接头，再测配合。

头部完整新增重量暂定30 g仍无通过证据：头戴塑料件切片预测已约21.87 g，尚未计入光机、PCB、FPC及头部实际承托线缆。实物总重、眼部及个人帽檐间隙、光学对位/可读性、真实零件公差、PLA材料、线束卸力与释放、供电及热行为均须独立验证，不能以零切片警告或静态模型代替。
