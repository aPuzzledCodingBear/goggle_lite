# R14 / T113 head mount + C17.3C controller — engineering diagnostic, 2026-12-24

**Disposition: digital engineering and native slicing evidence only.** The proposed specimen remains an empty, unpowered, detached flat-table mechanical fit sample. No new physical print, material qualification, powered test, or wearable release has occurred. Prior [T88/C16 diagnostic](2026-12-24-r14-t88-c16-mechanical-diagnostic.md) evidence remains historical and must not be mixed with this geometry.

## Design and counterexample-driven review

The display/compute/energy architecture, right-eye optical engine with its original static FPC and HDMI driver in one long rigid box, downward HDMI orientation, cap attachment and continuous ±15° mechanical adjustment are retained. The controller keeps the original boards, two rotary controls, Back button, interfaces and ventilation. All redesigned structural components use ordinary PLA and screwless retention. The revised controller replaces six redundant locking pieces with two independent T-bridge/cross-pin/closed-gate paths and positive locating shoulders; local board/port retainer clearance is revised without arbitrarily thinning the whole enclosure.

| Counterexample | Design and verification response |
|---|---|
| Nominal clearance alone missed combined printing/placement error. | Inspect actual local solid geometry; combine each mating surface's signed dimensional deviation with relative displacement, not merely a single nominal clearance. The earlier controller's 0.65 mm track gap and 0.60 mm pin clearance were insufficient against a 0.75 mm combined case. Increase clearance at the actual contact sections and recheck positive capture. |
| A nominal section calculation counted material that did not form a continuous load path, and weaker receiving-neck sections failed. | Inspect connected BRep material and the weakest section under the actual load direction, including eccentric and single-sided loading; strengthen the real neck and transfer bridges instead of counting disconnected or obstructed material. Do not assume layer-parallel strength where layer-normal weakness governs. |
| First contact, prescribed wedge travel or a geometric stop was incorrectly treated as confirmed preload. | Separate reversible insertion, first contact, closure of both working faces, elastic deformation, force and sustained frictional holding. Increase the contact section and fixed bridge, correct the individual wedge's entry/withdrawal and actual travel stop. A stop bounds travel, not force; a positive CAD overlap after closure signifies required deformation, not a collision-free proof. |
| Some legal assembly or withdrawal paths were blocked after a reinforcement or tolerance change. | Test the complete intended forward and reverse path, each intentional locking step, and unintended escape directions; rerun affected paths against the actual revised solids rather than carrying forward a superseded result. |

Selected bounded geometry screens: the controller's 21 valid printed solids have 210 nominal pair checks without intersection; 2,400 original-function paths, 1,895 new locking/path cases and 7,290 reference-board sitting/connector cases cleared in their defined sampled domains. The new head wedge's 116 sampled insertion/withdrawal poses at nominal dimensions and four relative ±0.25 mm corner variants cleared 580/580 tests. In both designs, larger ±0.50 mm sensitivity cases still produce explicit failure examples; the test domains are not a continuous global clearance certificate. Alternate jaw pairs and axle sizes are mutually exclusive fit candidates, not additional simultaneous installed parts.

### Bounded mechanics and precision

The head's primary torque transfer and connected neck are checked using actual BRep material, conservative local section reductions, and a reference layer-normal PLA screen of 9.33 MPa normal/equivalent stress and 5.39 MPa shear (analytical assumptions, not tested allowable stresses). A defined 200 N·mm total moment vector with a separate near-axis local load covers selected engineering screens, not arbitrary combined loads. An extra 5 N same-direction local load at 9 mm lever arm produces a calculated equivalent stress of about 9.43 MPa, exceeding the 9.33 MPa screen. The controller's sampled 10 N eccentric single-side case gave 5.66 MPa at the base section and 8.02 MPa at a pin wing; removing 0.50 mm per surface produced failing cases. These numbers identify boundaries for later instrumented tests, not guaranteed safe operating loads.

A representative two-face friction sensitivity uses T_hold = 2 μ r_eff η F. For μ=0.25, r_eff=8.43 mm, retained fraction η=0.7, and 200 N·mm, the illustrative force is about 67.8 N. The analytical contact and fixed-root screen gives an upper comparison point of 84 N under its assumptions; larger values and larger erosion cases fail. Neither value is an instruction to apply that force. Actual closures, pressure distributions, friction, compliance and retained preload are unmeasured; do not attempt preload on an assembled wearable device. The nominal 4.70 mm bore radius and 3.75 mm default shaft radius give 0.95 mm radial clearance; combining opposing 0.25 mm dimension deviations with a two-axis relative corner displacement gives 0.95−0.50−sqrt(2)×0.25≈0.096 mm remaining clearance. Real concentricity and printed dimensions must be measured; tighter optional axles are not universally compatible.

## Manufacturing evidence

Actual native slicing used the Bambu Lab P1S profile, 0.4 mm nozzle, 0.20 mm layers, five walls, 35% sparse infill and PLA Basic. All 39 source objects were matched to their final mesh/orientation/support settings and native outputs. The two large controller parts remain isolated; the lid uses a side-vertical orientation and an explicit 8 mm outer brim. Three other plates are single-colour groups. All five actual offline slices exited successfully with zero warnings and zero filament changes.

| Plate | Objects | Model material (g) | Total material (g) | Predicted time |
|---|---:|---:|---:|---:|
| Black group | 10 | 15.7463 | 15.8304 | 37m 38s |
| Gray group | 21 | 55.9007 | 58.2731 | 2h 20m 25s |
| Red group | 6 | 15.9085 | 18.5366 | 46m 03s |
| Black base | 1 | 56.7312 | 61.0979 | 1h 47m 24s |
| Gray lid | 1 | 33.1992 | 37.0007 | 1h 13m 49s |
| **Total (unrounded source sum)** | **39** | **177.48585** | **190.73869** | **6h 45m 18s** |

The plate totals are slicer predictions (including support/adhesion as applicable), not measured material or elapsed print time. Totals use unrounded native values; rounded individual times can differ by one second. Actual sampled extrusion centerlines did not leave the net bed or corner keepout on the three combined plates. One tall gray part's auto brim extended beyond its provisional per-object reserve, but its complete centerline bounding box remained at least 7.47 mm from every other sampled model/support path envelope; this is not a proof of physical nozzle clearance or tall-part stability. Supports are needed on critical root/rotor parts. In a 0.5×0.5×0.2 mm toolpath centerline grid, the studied root and rotor had 2,783 and 2,529 interface cells respectively. A 26-direction, 1 mm-radius staged-access screen (0.25 mm bead margin; 2 mm local contact region omitted) found 2,765 and 2,520 accessible after assumed removal of other supports. Some narrow points remained; a curved connected path is not a straight tool path or demonstrated detachment force. No forceful support removal is qualified.

The independently sliced 18 head parts predict 32.145137 g of model plastic without supports, already above the earlier provisional 30 g complete head-borne mass target. Actual optics, electronics, cables and supports carried by the head are not weighed. Do not interpret the changed weight as a verified wearable trade-off or use the model-only mass as total assembly mass.

## Physical acceptance remains open

Inspect actual print quality, dimensions, layer bonds and removable-support damage; check reversible empty assembly and each lock/retainer using the intended paths without forcing. Reference equipment is not actual measured hardware. Instrumented detached fixtures and appropriate protection are required for subsequent force/displacement, twist, slip, retention, creep/temperature, cyclic/impact and safe cable-release tests. The real optics, eye clearance and motion envelope, effective eye box, cap fit, power/thermal and electrical configuration remain separate acceptance items. No operation, wear, cycling or driving is supported by this checkpoint.

## 中文摘要

**状态：仅数字工程试样；未打印、未通电、未戴用。** 保持右眼光机、原静态FPC与HDMI板在同一长盒、HDMI向下、帽檐和连续±15°调节；独立控制盒原板、旋钮、返回键、接口及通风不变。普通PLA免螺丝，头18件、盒21件。新盒双T桥/横销/闭环闸门和硬定位肩替代六件冗余锁件；选配爪、选配轴互斥，不计39主件。

早期四类反例分别为组合公差、实际连续承力颈、首次接触被误当真实预紧、局部加固后合法退装路径受阻。以实际实体、最弱连续截面、相对角点及双向动作复验修正；锁角须区分接触、两面闭合、弹性位移、真实力和持续摩擦，止挡只限位不等于限力。控制盒210对名义、2400原功能、1895新锁、7290参考板坐落路径均在定义采样域通过；头部楔实际116姿态×五个名义/相对角点组580/580。±0.50 mm敏感工况仍有明确失败，不能放宽±0.25 mm已验证的有界组合域。

力学只是筛查：最弱层参考9.33/5.39 MPa，不是实物许用值；同向额外5 N、9 mm力臂产生9.43 MPa反例。两摩擦面模型的67.8–84 N仅用于说明在假设条件下的比较窗口，非操作力值；没有真实摩擦、接触、蠕变或材料证据，不能宣称稳锁。完整头戴原30 g暂定目标仍未达，打印头部塑料预测已经32.145137 g，光机、板线等实际总重未测。

五盘单色39件实切5/5退出0、无警告、无换料，模型177.48585 g、总190.73869 g、预计6小时45分18秒。实际网格、方向、支撑和挤出路径核对通过；灰盘长盒裙边与其他实际模型/支撑路径最小包围框间距7.47 mm。支撑通道筛查不是实际可拆力认证，禁止强撬。只支持离体、无电、平桌轻手空壳试装；材料、配合、力学、线束释放、帽檐、眼部净空/光学、电气及热行为仍须独立实测，未完成不得带载、通电、佩戴或骑行/驾驶。
