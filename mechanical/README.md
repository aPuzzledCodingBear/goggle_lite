# Mechanical design inputs

## English

The design validates separate display, compute, and energy modules. This directory will hold source CAD, STL/STEP exports, and printing parameters. No manufacturing dimensions are inferred from missing source images.

For sustained wear, minimize the complete head-borne assembly, not only the optics. Record installed mass/balance, protrusion, plug/cable envelope, and each retained component's necessity. Support cable weight independently. Do not sacrifice eye clearance, adjustment travel or strength for smaller dimensions. Compare against unmodified eyewear in staged wear trials; see [wearability rationale](../docs/wearability.md).

- goggles_mount: retain the original optics/FPC assembly; allow vertical, lateral, depth, and angle adjustment, then lock it.
- driver_enclosure: place the HDMI driver near the frame/headband connection with connector clearance and strain relief.
- pendant: Zero and CCPA form the compute module. A finished external USB power bank is the energy module; retain its original enclosure. Provide a detachable USB connection and strain relief, with no custom cell/charger compartment.
- controls: print the EC11-compatible wheel, button caps, guides, and travel stops.
- cable_retainer: use gentle bends and strain relief; cables must release when the neck strap breaks away.

### Power and CarPlay control box

Use a finished external USB power bank as the 5 V source. The box houses the Pi Zero 2 W and two control PCBs, with external access to PWR IN, OTG DATA, and Mini HDMI. The CPC200-CCPA retains its own enclosure outside the box and connects to OTG DATA via the existing USB-A female OTG lead. The iPhone connects wirelessly to the CCPA. Use the existing verified HDMI cable for the first enclosure fit. The two encoders and Back button form a removable control panel. Vehicle electrical integration is outside the project scope.

### OL23 clip-on prototype

Start with a removable, padded clip on an accessible rigid frame edge. A separate carrier supports the OL23 housing on its mechanical surfaces and keeps the optical area and FPC clear. Use a lateral slot and a replaceable wedge shim to try different offsets and angles before fixing the geometry. Anchor the cable to the frame so cable pull does not rotate the carrier. This concept assumes the frame has a suitable clip surface. Measure that edge's thickness, usable length and cross-section, plus the OL23 housing's support surfaces and the worn eye clearance, before making CAD.

Measure mounting holes, maximum component heights, connector/plug envelopes, goggle depth, and eye clearances before enclosure design. Approximately 80×50×30mm is a target, not a final dimension. PETG provides rigid structures; TPU provides cushioning. Test printed fits before assembly.

The optical assembly must not contact the eye during slipping or impact. Reversible modification does not preserve the goggle's original impact certification. Initial validation is stationary in a controlled environment.

---

# 中文 · 结构设计输入

结构用于验证显示、运算与能源模块分离；模块接口需可识别和拆换。

本目录后续存放源CAD、导出STL/STEP及打印参数。当前没有依据缺失原图虚构可制造尺寸。

为长期佩戴，减重缩小的对象是完整头部装配，而非仅光机。记录安装后的重量／平衡、突出尺寸、插头线缆包络，以及每个本地部件保留的必要性。独立支撑线缆重量，不能牺牲眼部间隙、调节行程或强度来缩壳。与原眼镜对比逐级试戴，见[佩戴需求论证](../docs/wearability.md)。

- goggles_mount：保留原厂光学组件和FPC整体；上下、左右、前后及角度可调，调整后锁定。
- driver_enclosure：沿镜框/头带连接处布置HDMI板，留插拔空间和应力释放。
- pendant：Zero和CCPA构成运算模块；成品外置USB充电宝为能源模块，保留原外壳。设计可拆离USB接口及应力释放，不设计裸电芯／充电板仓。
- controls：EC11轴配合滚轮、按键帽、导向和限位均自行打印。
- cable_retainer：线束缓弯、抗拉固定；挂绳脱离时线缆也需释放。

### 供电与 CarPlay 控制盒

盒内放 Pi Zero 2 W 和两块控制 PCB，盒外可插拔 `PWR IN`、`OTG DATA` 和 Mini HDMI。CPC200-CCPA 保留原壳放在盒外，经现有 USB-A 母口 OTG 线接 Pi 数据口。iPhone 无线连接 CCPA，外置成品充电宝接 Pi 的 `PWR IN`。首版用现有已验证的 HDMI 线试装。两个旋钮和独立返回键组成可拆控制面板。

[A4 实物试摆图](hardware-fit-trial.svg) 上有 94 × 44 mm 面板与控件中心、Pi Zero 2 W 裸板外形及固定孔中心、帽沿测量示意。以 100% 打印，分别量两根 100 mm 刻线，均在 99.5–100.5 mm 再开始试摆。按图对准 Pi 板，插上实际线缆，标记 HDMI、OTG 和供电插头及自然线弯。面板线框和孔中心用于对位。板框、开孔和壳体深度需用实际部件试配后定稿。[Pi Zero 2 W 原厂机械图](https://pip-assets.raspberrypi.com/categories/584-raspberry-pi-zero-2-w/documents/RP-008358-DS-1-raspberry-pi-zero-2-w-mechanical-drawing.pdf)

### OL23 眼镜夹式原型

首版采用可拆软垫夹和独立托座。先按镜框有一段可夹持的硬边考虑，有实物后再定夹位。夹子咬合镜框，托座承托 OL23 外壳的结构面，给光学区和原厂 FPC 留出空间。托座用横向长孔试左右偏移，用可更换的楔形垫片试角度。线缆固定在镜框侧，避免牵拉托座。建模前记录夹位的边缘厚度、可夹长度和截面，OL23 外壳可承托的轮廓，以及佩戴时托座与眼睛的间隙。

先测量板孔、最高器件、连接器及插头包络、风镜净深和眼部间隙，再设计壳体。目标约80×50×30mm不是定稿尺寸。PETG做硬结构，TPU做缓冲，测试打印配合后再总装。

光机不得在佩戴滑动或受冲击时接触眼部；可逆改装不代表保留风镜原有防冲击认证。首次验证在静止受控环境进行。

## R6 + C0 print pack

[Right-eye cap clip and control box: STLs, color 3MFs, and print notes](print-packs/r6-c0/README.md). The C0 is a bench-fit prototype.

## R14 / T88 + C16 mechanical diagnostic (2026-12-24)

[Digital engineering evidence, three single-colour slicing results, and limited dry-fit boundary](../tests/test_results/2026-12-24-r14-t88-c16-mechanical-diagnostic.md). This ordinary-PLA screwless redesign is a diagnostic engineering sample, not another wearable print pack or production release.

[中文：数字工程证据、三盘单色切片及无电平桌试装边界](../tests/test_results/2026-12-24-r14-t88-c16-mechanical-diagnostic.md)。本轮普通PLA免螺丝重设计仅为工程试样，不是新的佩戴放行打印包或成品发布。

## R14 / T113 + C17.3C engineering diagnostic (2026-12-24)

[Combined-tolerance, load-path and lock-state counterexamples, revised CAD screening, and five single-colour slicing results](../tests/test_results/2026-12-24-r14-t113-c173c-engineering-diagnostic.md). This supersedes the earlier diagnostic geometry for evaluation purposes only; it is not a physical, powered, or wearable release.

[中文：组合公差、连续承力截面、真实闭锁状态反例及五盘切片证据](../tests/test_results/2026-12-24-r14-t113-c173c-engineering-diagnostic.md)。仅数字工程验证，不代表实物、通电或佩戴放行。
