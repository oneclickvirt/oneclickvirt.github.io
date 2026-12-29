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

## 统一宿主预检

在移动查看器的部署检查前，可以使用跨平台的只读预检汇总宿主能力。它不会拉取镜像、创建容器或修改宿主机：

```shell
curl -fSL https://www.spiritlhl.net/scripts/ocv-host-preflight.py -o ocv-host-preflight.py
python3 ocv-host-preflight.py --profile android-redroid
```

预检通过后，再使用本页的 `check-mobile-viewer.py` 验证已经部署的网页入口和客体桌面。预检的退出码和 `warn` 含义见[统一环境说明](../oneclickvirt/environment_modes)。

## 一键开设 ReDroid 容器 {#一键开设}

[ReDroid](https://github.com/remote-android/redroid-doc) 使用宿主机内核，[ws-scrcpy](https://github.com/NetrisTV/ws-scrcpy) 通过 ADB 连接 Android 并提供网页控制台。没有嵌套虚拟化的 VPS 也可以使用此方案，前提是宿主机允许加载所需内核模块和运行特权容器。

建议使用有 IPv4 的独立 Ubuntu 主机。旧版 Android 至少预留 1 核 CPU、2 GB 内存和 15 GB 磁盘空间，新版需要更多资源。脚本会检查 binderfs，必要时尝试加载 `binder_linux`。容器使用 memfd。ReDroid 16 还需要兼容 ashmem 的内核，在仅支持 64 位应用的 ARM64 主机上请选择 `_64only` 镜像。如果内核缺少相应支持，请先核对 [ReDroid 内核要求](https://github.com/remote-android/redroid-doc/tree/master/deploy)。

::: warning 先限制端口访问
[安装脚本](https://github.com/oneclickvirt/docker/blob/main/scripts/oneandroid.sh)为安卓使用特权容器。新版把 ADB 的 `5555` 和 ws-scrcpy 的 `8000` 绑定在 `127.0.0.1`。旧版安装请用 `docker port android` 和 `ss -lnt` 核对实际监听地址，并在云防火墙阻止外部访问这两个端口。Nginx 的登录验证只保护代理入口，默认使用明文 HTTP。请通过受信任的私网或 VPN 访问，公网访问需另行配置 HTTPS 和访问控制。
:::

### 安装与登录

以 root 身份执行以下命令。脚本创建 `android` 和共享其网络的查看器 `ocv-scrcpy-android`。每台主机部署一组。先确认 Nginx 可以使用端口 `80` 并加载 `/etc/nginx/conf.d/*.conf`。若已有 `ws-scrcpy.service` 或旧的 `reverse-proxy` 站点，请先确认归属并备份。新脚本不会替你删除旧服务。

```shell
curl -fsSL https://raw.githubusercontent.com/oneclickvirt/docker/main/scripts/create_android.sh -o create_android.sh && bash create_android.sh
```

也可通过国内镜像下载入口脚本。后续安装依赖仍需访问 GitHub 和 GitHub Raw。

```shell
curl -fsSL https://cdn.spiritlhl.net/https://raw.githubusercontent.com/oneclickvirt/docker/main/scripts/create_android.sh -o create_android.sh && bash create_android.sh
```

1. 输入镜像列表中的**序号**选择安卓版本，留空默认使用 `8.1.0-latest`。网页用户名默认为 `onea`，密码留空时随机生成。无人值守安装时设置环境变量 `noninteractive=true`，可用 `ANDROID_WEB_PASSWORD` 指定密码。
2. 脚本在容器内启动查看器，无需在宿主机上安装 Node.js 或重启。默认等待 180 秒，连续两次确认安卓启动和查看器响应后，再验证 Nginx 拒绝未登录请求且允许正确凭据。慢速宿主机可以运行 `ANDROID_BOOT_TIMEOUT_SECONDS=600 bash create_android.sh`。
3. 绑定域名时，先将域名的 A 记录指向服务器 IPv4，再按提示选择 `yes`。留空则使用 IP。浏览器打开 `http://服务器IPv4/` 或 `http://绑定的域名/`，用下一步的凭据登录后，在设备列表点击 **H264 Converter**。
4. 如需找回凭据，在服务器执行 `cat /root/android_info`。文件中包含明文密码，请勿公开。

### 安装 APK 文件 {#安装apk文件}

在设备列表中点击 **list files**，进入 `/storage/emulated/0/Download`，拖入 APK 并等待上传完成。回到安卓桌面，在文件管理器的下载目录中点击 APK，按提示确认安装。

### 重启、排查与移除

两个容器都使用 `unless-stopped`。手动停机先停查看器，启动时先启动安卓。可在宿主机检查端口和日志，使用 Python 3.8 及以上版本运行检查脚本。

```shell
docker port android
docker logs --tail 50 android
docker logs --tail 50 ocv-scrcpy-android
docker exec ocv-scrcpy-android adb devices
nginx -t
curl -fSL https://www.spiritlhl.net/scripts/check-mobile-viewer.py -o check-mobile-viewer.py
python3 check-mobile-viewer.py android --wait 180
```

- 脚本检查安卓启动标志和本机查看器。若 ADB 映射到了公网，先处理端口映射。排查登录页的 `401` 时检查凭据，`502` 时检查查看器日志。自建反向代理还要支持 WebSocket 转发。
- 更换版本前先运行 `docker stop ocv-scrcpy-android android`，备份 `/root/android/data` 并确认数据兼容，再执行 `docker rm ocv-scrcpy-android android`。重新安装默认复用数据，失败时保留数据目录。
- 停用入口时先核对 `/etc/nginx/conf.d/oneclickvirt-android.conf`、`/etc/nginx/oneclickvirt-android.htpasswd` 和 `/root/android_info`。确认仅供本实例使用后再移除，运行 `nginx -t` 并重新加载 Nginx。

## Docker-Android 宿主预检

Docker-Android 需要 x86_64、至少 8 个可见 CPU、12 GiB Docker 内存、`/dev/kvm` 和 16 GiB Docker 存储空间。可先运行只读预检：

```shell
python3 ocv-host-preflight.py --profile android-emulator
```

如果尚未下载脚本，请先按上面的命令获取 `ocv-host-preflight.py`。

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

使用上面的 Docker 命令部署后，可以在 Docker 宿主机用 Python 3.8 或更新版本运行[检查脚本](https://www.spiritlhl.net/scripts/check-mobile-viewer.py)。脚本自动读取本机映射端口并输出 SSH 隧道命令，不会更改容器或端口配置。脚本检查 noVNC、Android 启动标志和前台窗口。若仍在初始化、窗口服务不可用或出现无响应弹窗，脚本会继续等待。桌面能否操作仍需打开浏览器确认。

```shell
curl -fSL https://www.spiritlhl.net/scripts/check-mobile-viewer.py -o check-mobile-viewer.py
python3 check-mobile-viewer.py android-web --wait 1800
```

去掉 `--wait` 只检查一次。退出码 0 表示通过，1 表示未就绪或不可用，2 表示配置有误。网页入口必须只有一条绑定到 `127.0.0.1` 的映射。
