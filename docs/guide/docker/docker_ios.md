---
outline: deep
description: 在 ARM64 Linux 或 Apple 芯片 Mac 上用 Docker 部署 iDroid，通过浏览器访问 iOS，并用 SSH 隧道连接远程服务器。
---

# 在浏览器中使用 iOS（iDroid）

[iDroid](https://github.com/tiann/iDroid#running-in-docker) 通过 `ikernel` 提供 iOS 所需的内核接口，让 iOS 程序在 ARM64 主机上运行。部署 Docker 镜像后，用浏览器打开内置的 Web Viewer 就能查看画面、点击和滑动，无需先安装 Android 或下载 APK。

::: warning 实验性方案
iDroid 仍在开发中，部分应用和系统服务可能无法正常使用。镜像不含 Apple 固件。首次启动会从 Apple 服务器下载固件，请先确认你的用途符合 Apple 的许可条款。
:::

## 检查 Docker 环境

- **Linux 服务器**需要原生 ARM64（`aarch64`）处理器和 5.13 或更高版本的内核。尚未安装 Docker 可参考 [Docker 主体安装](./docker_install)。`--platform linux/arm64` 只负责选择镜像架构，无法让普通 x86_64 VPS 满足运行条件。
- **Apple 芯片 Mac** 可使用 OrbStack、Docker Desktop 或 Colima。检查分配给 Docker 虚拟机的资源。
- **内存和磁盘**方面，上游建议为 Docker 分配至少 8 GB 内存，并在存放数据卷的磁盘上预留约 40 GB 可用空间。首次启动需下载约 11 GB 固件。

在部署主机上执行以下命令，核对 Docker 实际使用的架构、内核和内存。

```shell
docker info | grep -E 'Architecture:|Kernel Version:|Total Memory:'
```

如需按 OneClickVirt 的配置要求做只读预检，可在 Docker 宿主机上用 Python 3.8 或更新版本执行以下命令。脚本不会拉取镜像、创建容器或修改宿主机设置。

```shell
curl -fSL https://www.spiritlhl.net/scripts/check-mobile-viewer.py -o check-mobile-viewer.py
python3 check-mobile-viewer.py --preflight ios
```

脚本核对 ARM64、Linux 5.13 及以上版本和至少 8 GiB 的 Docker 内存。仍需确认处理器为原生 ARM64，且允许使用 `seccomp=unconfined`。脚本还会检查 Docker 默认卷目录是否有 40 GiB 可用空间。目录不可读或位于独立虚拟机时，请在对应环境核实。退出码 1 表示有条件不满足或无法确认。

## 统一宿主预检

在启动 iDroid 前，可以用只读预检自动汇总 ARM64、Docker 内核、内存和磁盘条件：

```shell
curl -fSL https://www.spiritlhl.net/scripts/ocv-host-preflight.py -o ocv-host-preflight.py
python3 ocv-host-preflight.py --profile ios
```

脚本不会拉取镜像、创建容器或修改宿主机。它不能替代 `seccomp=unconfined` 的实际容器启动验证，`warn` 结果需要按本页步骤确认。

## 启动 iDroid

上游启动命令需要 `seccomp=unconfined`，会关闭 Docker 对该容器的默认系统调用过滤。建议使用独立的测试环境。下例只在本机监听 `8080`，请勿将控制页面直接开放到公网。

```shell
docker run --rm -it --name idroid-web \
  --platform linux/arm64 \
  --security-opt seccomp=unconfined \
  -p 127.0.0.1:8080:8080 \
  -v idroid-data:/data \
  ghcr.io/tiann/idroid:latest
```

首次启动时保持终端打开，等待固件下载和解包。看到 `[web-panel] listening` 后即可连接，此时 iOS 可能仍在启动。若希望关闭 SSH 窗口后继续运行，首次执行时可把 `--rm -it` 换成 `--rm -d`，再用 `docker logs -f idroid-web` 查看进度。

## 打开浏览器

**本机部署**时，直接打开 `http://127.0.0.1:8080/`。

**远程服务器部署**时，在自己电脑上另开终端，将 `user@server` 换成服务器的 SSH 用户名和地址，执行以下命令并保持连接。

```shell
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:8080:127.0.0.1:8080 user@server
```

在自己电脑的浏览器打开 `http://127.0.0.1:8080/`。如果本地端口已被占用，只把 `-L` 后的第一个 `8080` 改成 `18080`，再访问 `http://127.0.0.1:18080/`。

看到 iOS 主屏幕后，点击图标、拖动屏幕，或点击 **Home Swipe** 返回主屏幕。页面上的 **Wake / Power** 可用于唤醒屏幕。

## 停止与再次启动

在前台运行时按 `Ctrl+C`，或在部署主机的另一个终端执行以下命令。

```shell
docker stop idroid-web
```

`--rm` 会在退出后移除容器。系统和应用数据保存在 `idroid-data` 卷中。再次执行相同的启动命令即可复用已经准备好的系统。更换或删除数据卷会使新容器无法读取原有数据。

## 页面打不开或一直显示 Booting

在部署主机上另开终端检查。

```shell
docker logs --tail 50 idroid-web
curl -fsS http://127.0.0.1:8080/api/status
```

- **连接被拒绝**时，先看日志。固件准备完成后 Web Viewer 才开始监听。若容器已退出并被自动移除，改用前台命令查看报错。
- **状态接口有响应**时，`connected` 为 `true` 且 `frames` 大于 `0` 表示查看器已收到画面。若仍在等待第一帧，检查启动日志。无需向公网开放提示中的内部端口 `27042`。
- **服务器上能访问，本地浏览器打不开**时，检查 SSH 隧道是否仍在运行，以及浏览器端口是否与本地转发端口一致。

更多设置见上游的 [Dockerfile](https://github.com/tiann/iDroid/blob/main/Dockerfile) 和 [Compose 示例](https://github.com/tiann/iDroid/blob/main/docker-compose.yml)。如需运行安卓，请参阅[在浏览器中使用 Android](./docker_android)。

## 自动检查本机 Docker 的网页入口

使用上面的 Docker 命令部署后，可以在 Docker 宿主机用 Python 3.8 或更新版本运行[检查脚本](https://www.spiritlhl.net/scripts/check-mobile-viewer.py)。脚本自动读取本机映射端口并输出 SSH 隧道命令，不会更改容器或端口配置。脚本检查 Web Viewer 是否已连接并收到画面，不请求截图。

```shell
curl -fSL https://www.spiritlhl.net/scripts/check-mobile-viewer.py -o check-mobile-viewer.py
python3 check-mobile-viewer.py idroid-web --wait 7200
```

去掉 `--wait` 只检查一次。退出码 0 表示通过，1 表示未就绪或不可用，2 表示配置有误。网页入口必须只有一条绑定到 `127.0.0.1` 的映射。
