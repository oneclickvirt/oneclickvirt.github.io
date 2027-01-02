---
outline: deep
description: 根据服务器的架构、Binder 和 KVM 支持情况，选择 ReDroid 配合 ws-scrcpy 或 Docker-Android 配合 noVNC，在浏览器中操作 Android。
---

# 在浏览器中使用 Android {#在docker中开设android虚拟机}

Android 在安装了 [Docker](./docker_install) 的服务器上运行。浏览器负责显示画面和传递键鼠、触控操作。先检查宿主机条件，再选一种方案。

::: tip 通过 OneClickVirt 面板创建
新增的 Android 镜像默认停用。请管理员在**系统镜像**中搜索 `android`，核对节点类型和架构，点击所需版本的**激活**按钮。

按需要选择 ReDroid 或 Docker-Android 镜像。前者自动准备隔离的 Binder 设备和查看器，后者检查 KVM 并启动 noVNC。主控连续两次确认网页、安卓启动信号和前台窗口可用后，打开实例的**网页控制台**即可。以下命令仅用于独立部署。

使用内置 ReDroid 查看器时，主控会在 Android 启动后自动启动投屏，通过 WebSocket 读取 scrcpy 返回的显示编号和分辨率。创建时无需先打开查看器。进入**网页控制台**后，如果看到设备列表，点击对应设备的 **H264 Converter** 即可显示桌面。若 Android 系统服务在启动中重启，主控会核对投屏进程及启动时间，最多尝试两次重新连接失效的内置投屏服务。若最近 90 秒内出现系统进程、系统界面或桌面崩溃、无响应，主控会继续等待。网页能打开时，视频服务可能还在启动。无需对外开放 5555 或 8886 端口。自定义查看器无需实现内置投屏协议。

两个 ReDroid 16.0.0 标签默认等待 1800 秒，其他 ReDroid 标签默认等待 180 秒。可在**系统镜像**中修改客体启动等待时间。进入桌面后打开设置并返回主页，确认画面持续刷新且能响应输入。

面板中的 Docker-Android 需要 x86_64 和可用的 KVM，最低配置为 8 核、12 GiB 内存、16 GiB 磁盘。模拟器启动慢时，可以在**系统镜像**中单独调整客体启动等待时间。单位为秒，默认 1800 秒。内置 `emulator_9.0` 预设 3600 秒，用于首次加密和应用优化。填 `0` 恢复节点类型的默认值。主控自动设置镜像内部的检查间隔，并在设定的时限内独立检查桌面和 noVNC。

若 noVNC 已响应，但容器内唯一的本地模拟器持续显示 `offline`，主控会在原时限内尝试重连 ADB，最多两次。无需登录节点手动重连。只有安卓桌面和网页连续两次通过检查，任务才会显示就绪。

新建的 Docker-Android 实例每次启动都会获得独立的临时目录。主控保留模拟器数据卷，检查旧的设备锁，并在网页检查之外验证 VNC 握手。即使能打开 noVNC 页面，后端没有画面服务时仍会等待。
:::

::: details 如何确认安卓桌面可以操作？
以图中的 ReDroid 为例，点击 **Gallery**，再点底部圆形主页键返回。图库为空也能完成这个检查。其他版本可以打开设置再返回。若只看到 noVNC 背景或启动动画，继续等待客体启动，无需另装查看器。

![ReDroid 桌面上的图库图标及底部导航键](./images/redroid-home.webp)
:::

::: details Docker-Android 的全屏提示下面还有一个弹窗，怎么办？
**Viewing full screen** 是第一次进入全屏的提示。在已打开的控制台里，点 **Got it** 可以看到下面的内容。若出现 **System UI isn't responding**，可以先选 **Wait**，给系统一些时间。恢复后，从桌面上滑，打开 **Settings**，再按返回主屏幕的按钮，确认触控有效。

| 全屏提示挡住弹窗 | 选择等待 | 恢复后打开设置 |
| --- | --- | --- |
| ![Android 12 全屏提示，下面还有系统界面无响应弹窗](./images/android-overlay.webp) | ![系统界面无响应，等待按钮在关闭应用下方](./images/android-wait.webp) | ![恢复后从应用列表打开的设置页面](./images/android-settings.webp) |

**创建中的实例还不能从面板打开控制台。** 上图适用于已打开的 noVNC 会话。首启时若提示下方仍有无响应或崩溃弹窗，主控会继续检查，不会代点按钮。请等待任务结果，无需重复创建。若反复超时，先查宿主机负载、KVM 和可用内存。仅在系统仍有启动进展时，才延长这张镜像的客体启动等待时间。

节点管理员如需在创建期间查看画面，可在 Docker 节点用 `docker port 容器名 6080/tcp` 查出该实例的本机映射。核对容器名和 `127.0.0.1` 地址后，参照[下方 SSH 隧道示例](#docker-android)，只把转发规则中**最后一个** `6080` 换成查到的端口。保留本地浏览器地址不变，检查完关闭隧道。不要重新执行创建容器的命令或开放公网端口。
:::

## 独立部署方式

| 宿主机条件 | 部署方案 | 浏览器入口 |
| --- | --- | --- |
| x86_64 或 ARM64 Linux，内核支持 Android Binder，无需 KVM | [ReDroid 容器 + ws-scrcpy](#一键开设) | Nginx 登录页，默认端口 `80` |
| x86_64 Ubuntu，可使用 `/dev/kvm` | [Docker-Android 模拟器 + noVNC](#docker-android) | 本机端口 `6080` |

如果需要在浏览器中体验 iOS，请参阅 [iDroid 部署指南](./docker_ios)。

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
2. 脚本在容器内启动查看器，无需在宿主机上安装 Node.js 或重启。两个 ReDroid 16.0.0 标签默认等待 1800 秒，其他标签默认等待 180 秒。连续两次确认安卓启动、网页可访问且收到有效显示信息后，再验证 Nginx 拒绝未登录请求且允许正确凭据。慢速宿主机可以运行 `ANDROID_BOOT_TIMEOUT_SECONDS=600 bash create_android.sh`。
3. 绑定域名时，先将域名的 A 记录指向服务器 IPv4，再按提示选择 `yes`。留空则使用 IP。浏览器打开 `http://服务器IPv4/` 或 `http://绑定的域名/`，用下一步的凭据登录后，在设备列表点击 **H264 Converter**。
4. 如需找回凭据，在服务器执行 `cat /root/android_info`。文件中包含明文密码，请勿公开。

### 安装 APK 文件 {#安装apk文件}

在设备列表中点击 **list files**，进入 `/storage/emulated/0/Download`，拖入 APK 并等待上传完成。回到安卓桌面，在文件管理器的下载目录中点击 APK，按提示确认安装。

### 重启、排查与移除

两个容器都使用 `unless-stopped`。手动停机先停查看器，启动时先启动安卓。可在宿主机检查端口和日志。

```shell
docker port android
docker logs --tail 50 android
docker logs --tail 50 ocv-scrcpy-android
docker exec ocv-scrcpy-android adb devices
nginx -t
```

- 脚本检查安卓启动标志和本机查看器。若 ADB 映射到了公网，先处理端口映射。排查登录页的 `401` 时检查凭据，`502` 时检查查看器日志。自建反向代理还要支持 WebSocket 转发。
- 更换版本前先运行 `docker stop ocv-scrcpy-android android`，备份 `/root/android/data` 并确认数据兼容，再执行 `docker rm ocv-scrcpy-android android`。重新安装默认复用数据，失败时保留数据目录。
- 停用入口时先核对 `/etc/nginx/conf.d/oneclickvirt-android.conf`、`/etc/nginx/oneclickvirt-android.htpasswd` 和 `/root/android_info`。确认仅供本实例使用后再移除，运行 `nginx -t` 并重新加载 Nginx。

## 通过 Docker-Android 启动模拟器 {#docker-android}

[Docker-Android](https://github.com/budtmo/docker-android#quick-start) 在容器中运行 Android Emulator，通过 noVNC 提供网页桌面。以下示例使用 Android 14。先在 x86_64 Ubuntu 服务器上检查 KVM。

```shell
uname -m
ls -l /dev/kvm
```

架构应为 `x86_64`，且 Docker 必须能访问 `/dev/kvm`。如果服务器本身是虚拟机，请确认服务商已开放嵌套虚拟化。缺少 KVM 时可检查是否满足上面的 ReDroid 条件。

### 启动与连接

```shell
docker run -d --name android-web \
  --tmpfs /tmp:rw,nosuid,nodev,mode=1777,size=256m \
  -e EMULATOR_ADDITIONAL_ARGS="-no-snapshot" \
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

`sys.boot_completed` 返回 `1` 只表示安卓已发出启动完成信号，窗口服务仍可能无响应。如果 noVNC 可以连接但始终没有桌面，请检查 KVM 权限和容器日志。保留示例中的默认图形设置，上游的 `EMULATOR_GPU=host` 模式可能在无窗口状态下运行。

执行 `docker stop android-web` 停止实例，之后用 `docker start android-web` 启动。重新创建容器时沿用 `android-web-data:/home/androidusr` 即可复用模拟器数据。

### 已有容器重启后只有空白网页

在节点检查 `docker logs --tail 80 android-web` 和 `docker exec android-web tail -n 20 /home/androidusr/logs/display_screen.stderr.log`。如果有 `Server is already active for display 0`，先确认旧容器和数据卷归属。升级主控不会改变旧容器的挂载选项。

独立部署时，用 `docker inspect android-web` 检查 Mounts，确认数据在命名卷中。先停机并备份卷，再将旧容器改名保留，按上面的示例使用原来的镜像版本、设备型号、端口和卷名重建。不要同时运行两个使用同一卷的模拟器。面板托管的实例请先让管理员备份并确认恢复方式。删除或重装实例会回收托管卷，不能用来保留旧数据。
