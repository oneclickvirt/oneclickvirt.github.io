---
outline: deep
description: 根据服务器的架构、Binder 和 KVM 支持情况，选择 ReDroid 配合 ws-scrcpy 或 Docker-Android 配合 noVNC，在浏览器中操作 Android。
---

# 在浏览器中使用 Android {#在docker中开设android虚拟机}

Android 在安装了 [Docker](./docker_install) 的服务器上运行。浏览器负责显示画面和传递键鼠、触控操作。先检查宿主机条件，再选一种方案。

| 宿主机条件 | 部署方案 | 浏览器入口 |
| --- | --- | --- |
| x86_64 或 ARM64 Linux，内核支持 Android Binder，无需 KVM | [ReDroid 容器 + ws-scrcpy](#一键开设) | Nginx 登录页，默认端口 `80` |
| x86_64 Ubuntu，可使用 `/dev/kvm` | [Docker-Android 模拟器 + noVNC](#docker-android) | 本机端口 `6080` |

如果需要在浏览器中体验 iOS，请参阅 [iDroid 部署指南](./docker_ios)。

## 一键开设 ReDroid 容器 {#一键开设}

[ReDroid](https://github.com/remote-android/redroid-doc) 使用宿主机内核，[ws-scrcpy](https://github.com/NetrisTV/ws-scrcpy) 通过 ADB 连接 Android 并提供网页控制台。没有嵌套虚拟化的 VPS 也可以使用此方案，前提是宿主机允许加载所需内核模块和运行特权容器。

建议使用有 IPv4 的独立 Ubuntu 主机。旧版 Android 至少预留 1 核 CPU、2 GB 内存和 15 GB 磁盘空间，新版需要更多资源。脚本会尝试加载 `binder_linux` 和 `ashmem_linux`。如果内核缺少相应支持，请先核对 [ReDroid 内核要求](https://github.com/remote-android/redroid-doc/tree/master/deploy)。

::: warning 先限制端口访问
[安装脚本](https://github.com/oneclickvirt/docker/blob/main/scripts/oneandroid.sh)使用特权容器，将 ADB 端口 `5555` 映射到所有网卡。安装前请在云防火墙或安全组阻止外部访问 TCP `5555` 和 `8000`（ws-scrcpy）。Nginx 的登录验证只保护代理入口，默认使用明文 HTTP。请通过受信任的私网或 VPN 访问，公网访问需另行配置 HTTPS 和访问控制。
:::

### 安装与登录

以 root 身份执行以下命令。脚本固定使用容器名 `android`，每台主机只创建一个实例。它会安装并配置 Nginx，使用端口 `80`。已有网站的主机请先检查端口和 `/etc/nginx/sites-available/reverse-proxy` 是否已被占用。

```shell
curl -fsSL https://raw.githubusercontent.com/oneclickvirt/docker/main/scripts/create_android.sh -o create_android.sh && bash create_android.sh
```

也可通过国内镜像下载入口脚本。后续安装依赖仍需访问 GitHub 和 GitHub Raw。

```shell
curl -fsSL https://cdn.spiritlhl.net/https://raw.githubusercontent.com/oneclickvirt/docker/main/scripts/create_android.sh -o create_android.sh && bash create_android.sh
```

1. 输入镜像列表中的**序号**选择安卓版本，留空默认使用 `8.1.0-latest`。网页用户名默认为 `onea`，密码留空时随机生成。无人值守安装时设置环境变量 `noninteractive=true`，可用 `ANDROID_WEB_PASSWORD` 指定密码。
2. 如果脚本提示重启，请在重启宿主机后重新执行 `bash create_android.sh` 并再次填写选项。安装完成时才会显示登录地址和凭据。
3. 绑定域名时，先将域名的 A 记录指向服务器 IPv4，再按提示选择 `yes`。留空则使用 IP。浏览器打开 `http://服务器IPv4/` 或 `http://绑定的域名/`，登录后在设备列表点击 **H264 Converter**。
4. 如需找回凭据，在服务器执行 `cat /root/android_info`。文件中包含明文密码，请勿公开。

### 安装 APK 文件 {#安装apk文件}

在设备列表中点击 **list files**，进入 `/storage/emulated/0/Download`，拖入 APK 并等待上传完成。回到安卓桌面，在文件管理器的下载目录中点击 APK，按提示确认安装。

### 重启、排查与移除

`android` 容器采用 `unless-stopped` 重启策略。使用 systemd 的主机会启用 `ws-scrcpy.service`。其他主机通过 nohup 启动网页服务，需要自行配置开机启动。

```shell
docker ps -a --filter name=android
docker logs --tail 50 android
adb devices
nginx -t
```

- 登录返回 `401` 时检查用户名和密码。刚装完出现 `502` 时先等待 1～2 分钟再刷新。仍无响应时，在 systemd 主机执行 `systemctl status ws-scrcpy.service nginx`，其他主机查看 `/root/ws-scrcpy.log`。
- 能登录但白屏时，检查 `adb devices` 中是否有状态为 `device` 的设备，并查看容器日志中的内核模块错误。使用自建反向代理时，还需支持 WebSocket 转发。

更换版本时，先执行 `docker stop android`，备份 `/root/android/data` 后再执行 `docker rm android`。重新运行脚本会复用该目录，跨版本复用前请确认数据兼容性。

若要彻底停用网页入口，请同时停止 ws-scrcpy。systemd 主机可执行 `systemctl disable --now ws-scrcpy.service`。确认 `/etc/nginx/sites-enabled/reverse-proxy`、`/etc/nginx/sites-available/reverse-proxy`、`/etc/nginx/passwd_scrcpy_web` 和 `/root/android_info` 仅供本实例使用后再移除，运行 `nginx -t` 检查通过后重新加载 Nginx。

## 通过 Docker-Android 启动模拟器 {#docker-android}

[Docker-Android](https://github.com/budtmo/docker-android#quick-start) 在容器中运行 Android Emulator，通过 noVNC 提供网页桌面。以下示例使用 Android 14。先在 x86_64 Ubuntu 服务器上检查 KVM。

```shell
uname -m
ls -l /dev/kvm
```

架构应为 `x86_64`，且 Docker 必须能访问 `/dev/kvm`。如果服务器本身是虚拟机，请确认服务商已开放嵌套虚拟化。缺少 KVM 时可检查是否满足上面的 ReDroid 条件。

如需按 OneClickVirt 的配置要求做只读预检，可在 Docker 宿主机上用 Python 3.8 或更新版本执行以下命令。脚本不会拉取镜像、创建容器或修改宿主机设置。

```shell
curl -fSL https://www.spiritlhl.net/scripts/check-mobile-viewer.py -o check-mobile-viewer.py
python3 check-mobile-viewer.py --preflight android
```

脚本核对 x86_64、至少 8 核 CPU、12 GiB 的 Docker 内存，并以当前用户身份查询 KVM 接口。仍需确认容器内也能访问该设备。脚本还会检查 Docker 默认卷目录是否有 16 GiB 可用空间。目录不可读或位于独立虚拟机时，请在对应环境核实。退出码 1 表示有条件不满足或无法确认。

### 启动与连接

```shell
docker run -d --name android-web \
  --device /dev/kvm \
  -e EMULATOR_DEVICE="Samsung Galaxy S10" \
  -e WEB_VNC=true \
  -p 127.0.0.1:6080:6080 \
  -v android-web-data:/home/androidusr \
  budtmo/docker-android:emulator_14.0
```

本机部署时，直接打开 `http://127.0.0.1:6080/`。远程部署时，请保持端口只监听服务器本机。在自己的电脑上另开终端，将 `user@server` 换成 SSH 用户名和服务器地址，保持隧道运行。

```shell
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:6080:127.0.0.1:6080 user@server
```

在自己的浏览器打开 `http://127.0.0.1:6080/`，通过 noVNC 连接。等到安卓桌面出现后，即可点击或拖动操作。无需对公网开放 noVNC 或 ADB 端口。

### 检查启动状态与保存数据

```shell
docker exec android-web cat device_status
docker exec android-web adb shell getprop sys.boot_completed
docker logs --tail 50 android-web
```

`sys.boot_completed` 返回 `1` 说明安卓系统已启动完成。如果 noVNC 可以连接但始终没有桌面，请检查 KVM 权限和容器日志。保留示例中的默认图形设置，上游的 `EMULATOR_GPU=host` 模式可能在无窗口状态下运行。

执行 `docker stop android-web` 停止实例，之后用 `docker start android-web` 启动。重新创建容器时沿用 `android-web-data:/home/androidusr` 即可复用模拟器数据。

## 自动检查本机 Docker 的网页入口

使用上面的 Docker 命令部署后，可以在 Docker 宿主机用 Python 3.8 或更新版本运行[检查脚本](https://www.spiritlhl.net/scripts/check-mobile-viewer.py)。脚本自动读取本机映射端口并输出 SSH 隧道命令，不会更改容器或端口配置。脚本检查 noVNC 和 Android 启动标志。桌面能否操作仍需打开浏览器确认。

```shell
curl -fSL https://www.spiritlhl.net/scripts/check-mobile-viewer.py -o check-mobile-viewer.py
python3 check-mobile-viewer.py android-web --wait 1800
```

去掉 `--wait` 只检查一次。退出码 0 表示通过，1 表示未就绪或不可用，2 表示配置有误。网页入口必须只有一条绑定到 `127.0.0.1` 的映射。
