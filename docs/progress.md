# Progress · 2026-11-29

## English

[PCB A0.1, mechanical renders, and Raspberry Pi CarPlay handoff](handoff-2026-11-29.md)

### 2026-11-29 · USB-triggered CarPlay startup

- The CPC200-CCPA now activates FastCarPlay through udev and systemd. The dual-axis keyboard is ready before video starts. Unplugging leaves the app waiting. It reopened the reinserted box under the same process and service invocation. [Setup and rollback](../host/README.md#start-on-usb-insertion)
- Two successful hot-plug runs started FastCarPlay 0.78 s and 1.01 s after the udev event. In the timed retry, the iPhone handshake arrived after 11.48 s. One other insertion started the service, then the box disappeared at the USB layer. Physically reconnecting the box recovered it.
- A cold boot with the box attached reached the iPhone handshake 46.12 s after kernel boot. A separate cold boot without the box kept the video and GPIO services inactive. The user confirmed live CarPlay and both encoders, select and back in the cold-boot trials. The screen ran at 1024×768 at 60 Hz after cold boot.
- Removing autostart kept both services off after a reinsert. Manual video and dual-axis controls worked again. Reinstalling autostart and inserting the box with the original settings restored live CarPlay. The first displayed frame was not timed.
- The user accepted the normal controls after trying rapid turns, opening apps and returning. The isolated left-page trial reached Messages from Calendar, with the intermediate focus moves visible. The bench retains its normal navigation.

### 2026-11-28 · Small HDMI display and CarPlay focus

- On the Pi, software decoding restored prompt, correctly directed encoder response in the bench check. The rightmost Home icon on the last page became reachable. The current HDMI output was 1280×720 at 60 Hz using a runtime display override.
- A right detent at the end of an upper row still moved focus to the first icon on the lower row of the same page. The USB trace confirmed delivery of the right command. An alternate rotary mapping held at that edge, but five repeated left detents produced five complete USB writes and only one visible move.
- Separate horizontal swipe experiments changed pages in both directions. After a forward swipe removed focus, one Right focused the first icon in the upper row, and Down moved to the first icon in the lower row. After a reverse swipe, the first Left selected the upper-left icon on the destination page. Reaching its right edge required additional moves. The last page showed icons only in its upper row.
- In two isolated tests, one physical right detent from Messages at the upper-right edge of page 3 moved to Calendar at the upper-left of page 4. Decoded frames confirmed focus after 1.35 s and 1.39 s. The first test ended before the operator saw focus because the trial service stopped automatically. In the second test, a capture taken 12.9 s after the detent showed Calendar still highlighted with the trial service running.
- The Pi returned to the standard service with software decoding and 720p60 output. The candidate covers that single route. A fast turn can reach the edge before recognition and still pass the original cross-row command. The candidate remains isolated.
- Next, guard horizontal input while the row edge is being confirmed, then extend same-row navigation to the reverse direction and the lower row. On the small HDMI bench, verify focus on the final page, fast turns, both encoders, and app and Dashboard controls before deployment. USB-triggered startup remains deferred.

### 2026-11-27 · Control-panel PCB draft

- The power-bank-only box uses a removable panel for the two encoders and Back button. A keyed eight-way harness connects the panel to a passive Pi adapter. [Box arrangement](../mechanical/README.md) · [Electrical draft and trial template](../hardware/control-panel/README.md)
- Both draft schematics passed KiCad 10.0.8 ERC with zero errors or warnings. The exported netlists matched the expected connections and no-connects at all 68 pins. Prototype layout, physical mating, PCB DRC and fabrication output remain open.
- The EC11 side-view estimate is approximately 1 mm from the module PCB top to the pin center and 6 mm from the header housing to the pin tip. The next step is to lay out the two boards and an adjustable carrier for a 2.54 mm right-angle socket trial, then lock the fit on actual parts before fabrication. [Draft parts list](../hardware/control-panel/procurement.md)
- Continue control-box development on the existing small HDMI display. Revisit the OL23 and its adjustable mount separately.

### 2026-11-27 · Physical controls

- Software input over the FastCarPlay FIFO passed for Left, Right, Enter, and Backspace on the standard HDMI bench. The EC11 and a separate return button then controlled CarPlay through the same path in two short bench runs.
- Rotation initially pulled the encoder's switch input low with the module supply floating. With the module supplied at 3.3 V, ten detents produced no switch event. A separate press still registered.
- A Linux `uinput` bridge was tested on the Pi. Two four-action runs completed with matching Linux input events. The revised launcher passed an on-device module reload and a permissions rollback followed by re-enablement.
- With hardware decoding, one leftward move appeared only after a long delay. Three subsequent runs with software decoding and forced redraw showed the intended moves without the earlier seconds-long delay. On the Phone Favorites page, the first Backspace focused the Favorites tab and the second returned to the app grid.
- The second EC11 adds Up and Down. Three short HDMI bench checks passed. X turned three detents each way with immediate reversal, Y moved down and up once, and alternating the axes moved right, down, left and up. Each returned the focus to its starting point and matched the Linux input sequence. The longer press-count, restart and quantitative latency checks remain open.

### 2026-11-27 · OL23 waveguide

- The Pi identified the HDMI driver as `OL23B`. The external connection to the driver was HDMI alone. A 720p60 pattern was visible, followed by the FastCarPlay waiting screen and wireless CarPlay at the same timing. The display-mode override applies to the current boot only. See the [wiring record](../hardware/wiring.md).
- On the waveguide, alternating the two encoders moved focus right, down, left and up and returned it to the starting icon. The Pi logged the same sequence. The icon names and focus outline were legible.
- In the wear trial, the full image was visible and text was legible. The existing mount and lens contours differ, and the image appears to the right of center. Mount geometry and boot-time display recovery remain open.

### 2026-11-25 · Wireless HDMI bench

The Zero 2 W receives wireless CarPlay from an iPhone through a CPC200-CCPA and outputs it to a standard HDMI monitor. The user confirmed pairing and a normal picture. The project still validates display, compute and energy as separable modules, with CarPlay as the V1 workload.

| Check | Observed result |
|---|---|
| System boot | Raspberry Pi OS Lite 64-bit, Debian Bookworm. Local and SSH login worked. Boot and root filesystems were mounted read/write. No MMC, filesystem or undervoltage errors matched the checks in that boot after installation. Cold-boot repeatability remains unverified. |
| Native build | FastCarPlay built on the Zero 2 W at [f483456](https://github.com/niellun/FastCarPlay/commit/f483456318344710d2890fc7ee0d67608892dea2), with the USB compatibility patch applied for the bench run. The ARM64 executable launched with its dynamic libraries resolved. |
| USB receiver | The box enumerated as `1314:1521`. FastCarPlay opened it as a regular user after the scoped udev rule and USB configuration patch. |
| HDMI and decoder | The user confirmed the standard monitor showed a normal CarPlay picture. H.264 initialized through `h264_v4l2m2m` and `bcm2835-codec-decode`. Frame timing and sustained decode performance were not measured. |
| Reconnect | The iPhone automatically reconnected in **22.56 s** from starting the new FastCarPlay service, including **18.68 s** to USB box recognition and **3.88 s** from USB recognition to the phone-connected event. This single software-restart sample exceeded the **15 s** target on that timing basis. Five-run repeatability, screen recovery timing and cold boot remain open. |
| Remaining gates at this checkpoint | Software input, physical GPIO controls, display blanking, OL23 integration, audio behavior, detachable power and wear testing were still open. |

The original image passed exact-length readback on the Mac. Earlier first-boot MMC errors were followed by a mismatch between the card's disk identifier and its boot and mount configuration. Restoring the expected identifier enabled boot on the 16 GB card. The earlier intermittent I/O faults were not isolated. Card health, cold starts and sustained reliability are still open.

## 中文

[PCB A0.1、结构渲染和树莓派 CarPlay 交接](handoff-2026-11-29.md)

### 2026-11-29 · 插入 CarPlay 盒子后自动启动

- CPC200-CCPA 插入后由 udev 触发 systemd 启动 FastCarPlay，双轴虚拟键盘先就绪。拔出时程序留在等待画面，重插后由同一进程重新打开盒子。[安装与回退](../host/README.md#插入-carplay-盒子后自动启动)
- 两轮成功插入从 udev 事件到服务启动分别用时 0.78 秒和 1.01 秒。计时复测在插入后 11.48 秒收到 iPhone 握手。另有一次服务已启动，盒子却从 USB 枚举中消失，物理重插后恢复。
- 带盒冷启动在内核启动后 46.12 秒收到 iPhone 握手。空盒冷启动时视频和 GPIO 服务保持停止。用户确认两轮冷启动试验中的实时画面、双轴、确认和返回正常。冷启动后小屏实际输出为 1024×768@60。
- 移除自启后，实际复插期间两项服务都保持停止，随后原手动入口恢复画面与双轴操作。重装后用原配置再插一次，CarPlay 自动恢复。画面首帧未单独计时。
- 用户实测连续快转、进入应用和返回后接受现有操作。隔离左翻页试验从 Calendar 到达 Messages，中间的焦点移动可见。台架继续使用常规导航。

### 2026-11-28 · 小 HDMI 屏与 CarPlay 焦点

- 小屏台架继续采用软件解码。实测旋钮方向正确、响应迅速，可以移到末页最右图标。HDMI 本轮沿用运行时覆盖，输出为 1280×720 @ 60 Hz。
- 普通页上排行尾右转仍会跳到本页下排首个图标。USB 日志确认右移命令完整送达。另一组旋钮命令能在该行尾停住，但连续左转五格时，五条 USB 命令完整发出，焦点只移动一次。
- 单独发出的横向滑动手势已在两个方向上翻页。向右翻页后焦点消失，补一格右键选中新页上排第一个图标，再下移一格可到下排第一个图标。向左翻页后，首个左键选中上一页上排最左的图标，仍需额外移动才能到右缘。末页只有上排有图标。
- 隔离版两次实测均由实体旋钮右转一格，从第 3 页上排最右的 Messages 翻到第 4 页上排最左的 Calendar。解码画面分别在 1.35 秒和 1.39 秒确认焦点。首轮试验服务自动停止，操作者没看到焦点。第二轮保留画面，右转 12.9 秒后的抓帧仍显示 Calendar 高亮，当时试验服务正常运行。
- Pi 已恢复软件解码的常规服务，输出 720p60。候选目前只覆盖这条路径。快速转到行尾时，识别完成前仍可能放行原有跨行命令。候选暂留隔离入口。
- 下一步先避免行尾识别期间放行跨行命令，再补齐向左与下排的同行翻页。上正式入口前，在小屏实测末页焦点、连续快转、双轴及应用内与 Dashboard 的操作。USB 插入自启继续暂缓。

### 2026-11-27 · 控制面板 PCB 草案

- 控制盒固定使用外置充电宝，两个旋钮和返回键放在可拆面板上。带防反插的 8 芯线束连接面板与 Pi 无源转接板。[盒体方案](../mechanical/README.md) · [原理图和试摆图](../hardware/control-panel/README.md)
- 两份草案通过 KiCad 10.0.8 ERC，零错误、零警告。导出网表的 68 个引脚逐一符合预期。板布局、实物配合、PCB DRC 和制造文件仍待完成。
- 侧照换算的 EC11 试装估值为针中心高出模块 PCB 上表面约 1 mm、裸露针长约 6 mm。下一步做两板布局和可调托架，按 2.54 mm 直角母座试配，再用实物确认后定稿。[采购初稿](../hardware/control-panel/procurement.md)
- 控制盒后续先用现有的小 HDMI 显示器继续，OL23 和可调支架单独推进。

### 2026-11-27 · 实体控件

- 普通 HDMI 台架通过 FastCarPlay FIFO 验证了左、右、确认和返回。随后接入 EC11 和独立返回键，通过同一路径完成两轮快速台架验证。
- 模块电源悬空时，旋转会带动确认输入拉低。模块接 3.3 V 后，复测转动 10 格均未触发确认，单独按压仍有信号。
- Pi 上已试用 Linux `uinput` 桥接。两轮四个屏幕动作均完成，Linux 输入日志与操作一致。修订后的启动器通过了实机内核模块重新加载、权限回退及重新启用检查。
- 硬解码时曾出现左移长延迟。后续用软件解码和强制刷新做的三轮对照中，方向正确，未再复现秒级延迟。电话收藏页第一次收到 Backspace 时会聚焦 Favorites 标签，第二次才回到图标页。
- 第二只 EC11 控制上下。普通 HDMI 台架的三项原型短测均通过，分别是 X 轴连续顺拧三格并立刻反拧三格、Y 轴下和上各一格，以及双轴交替右、下、左、上一圈。每项都回到起点，画面与 Linux 输入序列一致。长次数按压、完整重启验证和量化延迟仍未完成。

### 2026-11-27 · OL23 光波导

- Pi 识别到 HDMI 驱动板自报 `OL23B`。驱动板对外只接 HDMI。720p60 彩条可见，随后同一时序下显示了 FastCarPlay 等待页和无线 CarPlay。显示模式覆盖仅在本次开机有效。[接线记录](../hardware/wiring.md)
- 通过光波导看到双旋钮依次使焦点右、下、左、上并回到起点。Pi 日志一致，图标名称和选中框清晰。
- 正常佩戴能看全，文字清晰。现有支架与镜片轮廓有出入，画面偏右。支架形状、位置以及重启后自动恢复画面仍待确认。

### 2026-11-25 · 无线 HDMI 台架

Zero 2 W 已能通过 CPC200-CCPA 接收 iPhone 无线 CarPlay，并输出到普通 HDMI 显示器。用户确认配对成功、画面正常。项目继续用 CarPlay 验证显示、运算和能源模块分离。

| 项目 | 实测结果 |
|---|---|
| 系统启动 | Raspberry Pi OS Lite 64 位，Debian Bookworm。本地和 SSH 登录成功，启动及根分区均可写。安装后检查的本次启动日志里未发现匹配的 MMC、文件系统或欠压错误。冷启动复测尚未完成。 |
| 本机编译 | 在 Zero 2 W 上编译固定版本 [f483456](https://github.com/niellun/FastCarPlay/commit/f483456318344710d2890fc7ee0d67608892dea2)，台架运行版本已应用 USB 兼容补丁。ARM64 程序能启动，动态库引用齐全。 |
| USB 盒子 | 实物枚举为 `1314:1521`。配置专用 udev 规则并应用 USB 补丁后，FastCarPlay 以普通账号打开盒子。 |
| HDMI 与解码 | 用户确认普通屏的 CarPlay 画面正常。H.264 经 `h264_v4l2m2m` 和 `bcm2835-codec-decode` 成功初始化。帧时序和持续解码性能尚未测量。 |
| 重连 | 单次软件重启，从启动新 FastCarPlay 服务到手机协议连上共 **22.56 秒**，其中识别盒子 **18.68 秒**，盒子识别到手机连上 **3.88 秒**。以此次计时口径超过 **15 秒**目标。五轮复测、画面恢复计时和冷启动尚未完成。 |
| 当时待验证 | 软件输入、GPIO 实物控件、显示黑屏、OL23、音频、可拆离供电和佩戴测试。 |

原版镜像曾在 Mac 上通过完整镜像范围读回校验。早期首次启动出现 MMC 写入错误，随后发现卡的磁盘编号与启动、挂载配置不一致。恢复预期编号后，16 GB 卡可以启动。此前的间歇 I/O 错误尚未归因，整卡健康、冷启动和持续可靠性仍待验证。
