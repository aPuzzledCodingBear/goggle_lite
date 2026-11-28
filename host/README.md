# Zero 2 W FastCarPlay bench

## English

The scripts in [fastcarplay](fastcarplay/) reproduce the Bookworm bench configuration. Requirements are Raspberry Pi OS Lite Bookworm arm64, a normal account with sudo and `plugdev` membership, internet access, an HDMI monitor, and the CPC200-CCPA variant enumerating as `1314:1521`.

Run from the Goggle Lite repository as the normal Pi user:

```sh
bash host/fastcarplay/install.sh
bash host/fastcarplay/run-bench.sh
journalctl -u goggle-fastcarplay-bench.service -f
```

Both scripts default to `$HOME/FastCarPlay` and accept a checkout directory as their only argument. The installer updates APT indexes, installs build/runtime dependencies, fetches the pinned upstream revision, checks and applies the compatibility patch, and builds the release with one job. It preserves the existing `conf/settings.txt`. A checkout at another revision or with unexpected tracked edits is rejected. Resolve those edits separately or use a fresh directory.

Connect the box to the Pi data port via USB OTG. The bench launcher installs the [scoped udev rule](fastcarplay/70-goggle-ccpa.rules) and sets the [decimal USB identifiers](fastcarplay/ccpa-1314-1521.conf) when no active USB IDs are set. It backs up the configuration before this change. Resolve conflicting IDs or an existing different rule before retrying. The program runs as the invoking regular user in a transient service. Stop it with `sudo systemctl stop goggle-fastcarplay-bench.service`. The video path uses SDL KMSDRM; iPhone pairing is performed locally with Bluetooth and Wi-Fi enabled. This manual launcher starts a temporary service.

### Source and test scope

The [compatibility patch](fastcarplay/ccpa-usb-configuration.patch) modifies [FastCarPlay f483456](https://github.com/niellun/FastCarPlay/commit/f483456318344710d2890fc7ee0d67608892dea2). The CPC200-CCPA exposes a vendor interface and a storage interface. When configuration 1 is already active, the patch skips the redundant `libusb_set_configuration` call, which failed with `LIBUSB_ERROR_BUSY` when the storage driver held its interface. USB reset, selecting configuration 1 when necessary, and claiming interface 0 remain part of the flow. Upstream authorship is retained and the patch is distributed under the upstream [GNU GPL v3 license](fastcarplay/COPYING).

The underlying patched build and bench configuration ran on the Pi. The public install entry point was checked on an isolated pinned-source fixture; fresh installation with these wrappers on another physical Pi remains unverified. See [observations and timing](../docs/progress.md) and the [upstream Pi guide](https://github.com/niellun/FastCarPlay/wiki/Raspbery-Pi-Setup).

### EC11 and back button

Wire the [bench-tested controls](../hardware/wiring.md) with the Pi powered off. The bridge requires `python3-libgpiod` and `python3-evdev` from Bookworm, an account in the existing `gpio` and `input` groups, and sudo for setup. Start the bridge before FastCarPlay to make the virtual input device available when SDL starts.

```sh
sudo apt-get install python3-libgpiod python3-evdev
bash host/fastcarplay/run-gpio.sh start
bash host/fastcarplay/run-bench.sh
```

The opt-in bridge registers **Goggle Lite GPIO controls** via Linux `uinput`. Turning clockwise emits Right, turning counterclockwise emits Left, pressing the encoder emits Enter, and the independent back button emits Backspace. The bridge runs as the bench user with a service-specific device group. Its setup grants `/dev/uinput` access through a dedicated rule. This manual launcher starts a temporary service.

For the second EC11 prototype, follow the [Y-axis wiring](../hardware/wiring.md) and run `GOGGLE_GPIO_Y=1 bash host/fastcarplay/run-gpio.sh start`. If the bridge is already active, use `restart` to change the axis setting. Clockwise on the second encoder emits Down, counterclockwise emits Up, and its push switch is left open.

From the CarPlay app grid, try one detent in each direction, press the encoder, then press Back. The focus should move right then left, open the selected app, and return one level. Use the [acceptance plan](../tests/test_plan.md) for fast reversal, 100 consecutive button presses and displayed response time. For diagnostic events, start or restart the bridge with `GOGGLE_GPIO_TRACE=1` and read `journalctl -u goggle-fastcarplay-gpio.service`. Run `python3 tests/test_gpio_uinput.py` to exercise the decoder with simulated input.

Use `bash host/fastcarplay/run-gpio.sh restart` to replace the virtual device. Use `stop` to release the GPIO lines and remove the virtual device while keeping the setup available, or `disable` to roll back the device permission and module setup it created. FastCarPlay can still run with its regular bench launcher.

### Start on USB insertion

On an existing dual-axis bench, run the manual GPIO and FastCarPlay launchers once to set up the USB and input permissions. Then unplug the CPC200-CCPA and install the USB rule and systemd units.

```sh
sudo python3 host/fastcarplay/install-autostart.py install "$(id -un)" "$HOME/FastCarPlay"
```

Plug the box into the Pi data port. The rule starts the normal FastCarPlay service for USB ID `1314:1521`. The two-axis virtual keyboard becomes ready before FastCarPlay starts. With the box present at boot, the USB device event starts the same service. Unplugging leaves FastCarPlay waiting. Reinserting the box lets the same process reopen it. The manual launchers use the same units while autostart is installed.

```sh
journalctl -b -u goggle-fastcarplay-bench.service -u goggle-fastcarplay-gpio.service
sudo python3 host/fastcarplay/install-autostart.py remove
```

After removal, plug the box back in and use `GOGGLE_GPIO_Y=1 bash host/fastcarplay/run-gpio.sh start` followed by `bash host/fastcarplay/run-bench.sh` to start manually. Removal keeps the existing scoped USB and GPIO permissions. If installation is interrupted, run the same install command again with the box unplugged or remove the partly installed configuration.

## 中文 · Zero 2 W FastCarPlay 台架

[fastcarplay](fastcarplay/) 内的脚本用于复现 Bookworm 台架。需要 Raspberry Pi OS Lite Bookworm arm64、拥有 sudo 和 `plugdev` 权限的普通账号、联网、普通 HDMI 显示器，以及 USB 枚举为 `1314:1521` 的 CPC200-CCPA。

在 Pi 上用普通账号进入 Goggle Lite 仓库后运行：

```sh
bash host/fastcarplay/install.sh
bash host/fastcarplay/run-bench.sh
journalctl -u goggle-fastcarplay-bench.service -f
```

两个脚本默认使用 `$HOME/FastCarPlay`，也可以传入一个源码目录。安装脚本刷新 APT 索引、安装构建和运行依赖、取固定版本、校验并应用补丁，再单线程构建 release。它保留已有 `conf/settings.txt`。若已有源码版本不匹配或存在额外的已跟踪修改，请先处理这些改动或改用一个新目录。

用 USB OTG 把盒子接到 Pi 数据口。启动脚本安装[仅匹配该盒子的 udev 规则](fastcarplay/70-goggle-ccpa.rules)。如果配置中还没有启用的 USB ID，先备份，再写入[十进制 USB ID](fastcarplay/ccpa-1314-1521.conf)。已有规则或 ID 有冲突时，先检查再重试。程序以当前普通账号由临时服务运行，可用 `sudo systemctl stop goggle-fastcarplay-bench.service` 停止。视频用 SDL KMSDRM。iPhone 打开蓝牙和 Wi-Fi 后在手机上完成配对。该服务未设置开机自启。

### 源码与验证范围

[兼容补丁](fastcarplay/ccpa-usb-configuration.patch)针对 [FastCarPlay f483456](https://github.com/niellun/FastCarPlay/commit/f483456318344710d2890fc7ee0d67608892dea2)。盒子同时提供厂商接口和存储接口。存储驱动占用接口时，重复调用 `libusb_set_configuration` 会报 `LIBUSB_ERROR_BUSY`。配置 1 已启用时，补丁跳过重复设置。设备重置、必要时选择配置 1、申请接口 0 的流程照常。保留上游署名，补丁遵循上游 [GNU GPL v3](fastcarplay/COPYING)。

打过补丁的程序和台架配置已在 Pi 上运行。公开安装入口已用固定版本的隔离源码检查，在另一台实物 Pi 上从头运行公开脚本仍待验证。[实测与计时](../docs/progress.md) · [上游 Pi 指南](https://github.com/niellun/FastCarPlay/wiki/Raspbery-Pi-Setup)

### EC11 与实体返回键

Pi 断电后，按[已实测接线](../hardware/wiring.md)连接 EC11 模块和独立返回键。需要 Bookworm 的 `python3-libgpiod` 与 `python3-evdev`，台架账号需要已有的 `gpio`、`input` 组和用于配置的 sudo 权限。先启动桥接，使 FastCarPlay 的 SDL 在启动时就能发现虚拟输入设备。

```sh
sudo apt-get install python3-libgpiod python3-evdev
bash host/fastcarplay/run-gpio.sh start
bash host/fastcarplay/run-bench.sh
```

桥接通过 Linux `uinput` 注册 **Goggle Lite GPIO controls**。顺时针旋转发出右键，逆时针发出左键，按下旋钮发出 Enter，独立返回键发出 Backspace。桥接以普通台架账号运行，通过专用设备规则和仅该服务获得的设备组访问 `/dev/uinput`。手动入口会启动临时服务。

第二只 EC11 按 [Y 轴接线](../hardware/wiring.md)连接，再用 `GOGGLE_GPIO_Y=1 bash host/fastcarplay/run-gpio.sh start` 启用。若桥接已运行，用 `restart` 切换。第二只旋钮顺转向下、逆转向上，按压开关悬空。

在 CarPlay 应用图标页先顺转一格，再逆转一格，然后按旋钮、按独立返回键。焦点应依次向右、向左，再打开选中应用、返回上一层。按[验收计划](../tests/test_plan.md)验证快速反转、连续 100 次按压和画面响应时间。启动或重启前加 `GOGGLE_GPIO_TRACE=1` 可记录诊断事件，用 `journalctl -u goggle-fastcarplay-gpio.service` 查看。运行 `python3 tests/test_gpio_uinput.py` 可用模拟输入验证解码。

运行 `bash host/fastcarplay/run-gpio.sh restart` 可重新创建虚拟设备。用 `stop` 可释放 GPIO 并删除虚拟设备，方便下次启动。用 `disable` 可回退本次设置的设备权限及内核模块。普通 FastCarPlay 仍可通过原台架启动脚本运行。

### 插入 CarPlay 盒子后自动启动

已有双轴台架先用手动入口各启动一次 GPIO 和 FastCarPlay，完成 USB 和输入权限配置。拔下 CPC200-CCPA 后安装 USB 规则和 systemd 单元。

```sh
sudo python3 host/fastcarplay/install-autostart.py install "$(id -un)" "$HOME/FastCarPlay"
```

把盒子插到 Pi 的 USB 数据口。匹配到 `1314:1521` 时启动常规 FastCarPlay，双轴虚拟键盘先就绪。带盒开机时由同一个 USB 设备事件触发。拔下盒子后 FastCarPlay 保持等待，重插后由同一进程重新打开盒子。安装期间手动入口使用同一组服务。

```sh
journalctl -b -u goggle-fastcarplay-bench.service -u goggle-fastcarplay-gpio.service
sudo python3 host/fastcarplay/install-autostart.py remove
```

移除后，用 `GOGGLE_GPIO_Y=1 bash host/fastcarplay/run-gpio.sh start` 和 `bash host/fastcarplay/run-bench.sh` 依次手动启动。移除会保留既有 USB 和 GPIO 权限。安装中断时，保持盒子拔出后重试同一个安装命令，也可以移除尚未装完的配置。
