---
outline: deep
---

# 在 Incus 中运行 Windows 虚拟机

::: tip 通过 OneClickVirt 面板创建
Incus 节点使用 `distrobuilder`。在节点准备好工具和依赖后，主控会修补 Windows 原版 ISO、配置系统盘、挂载镜像并启动虚拟机。目录中的 Windows XP SP3 x86 原版光盘缺少重打包所需的 WIM 文件，请用 [Proxmox](../pve/pve_windows) 安装。Windows 11 还需要节点支持虚拟 TPM。虚拟机运行后，打开控制台完成安装。若修补耗时长，可单独[调整该镜像的导入等待上限](../oneclickvirt/oneclickvirt_usage#安装和浏览器入口检查)。主控会尝试让系统盘优先于 ISO 启动。可直接看[安装器选盘截图](#panel-windows)，无需单独开放 SPICE 端口。
:::

## 检查 Incus 驱动

确保 `incus info` 输出中含有 `qemu`，否则无法创建 VM：

```shell
incus info | grep -i driver:
```

若显示只有 `lxc`，则incus的驱动不支持开设虚拟机，不需要看后续的教程了。

## 准备环境和修补镜像

在 `/root` 目录下按顺序执行以下命令：

```shell
apt update
apt install -y snapd libguestfs-tools wimtools rsync libhivex-bin libwin-hivex-perl genisoimage || apt install -y mkisofs
snap install distrobuilder --classic
# 重启加载一些配置
reboot
```

下载镜像并进行修补，如果你使用的是别的镜像，自行替换下载链接(不需要下载自带virtio的镜像，原始的镜像就够了)

自行下载Windows镜像的地址：https://github.com/ILLKX/Windows

支持修补的Windows镜像版本：https://linuxcontainers.org/distrobuilder/docs/latest/tutorials/use/#repack-windows-iso

下面的指南将以windows2019作为示例进行

```shell
curl -sSL https://download.testip.xyz/Windows/zh-cn_windows_server_2019_x64_dvd_19d65722.iso -o win.iso
distrobuilder repack-windows \
  --windows-arch=amd64 \
  win.iso \
  win.incus.iso
```

修补时长取决于程序何时添加完毕启动所需的驱动(未完毕时会一个个添加)。

有的耗时短有的耗时长，最长可能超过10~30分钟，建议在```screen```或```tmux```中挂起执行

修补完毕后可删除原始的镜像：

```shell
rm -f win.iso
```

## 创建虚拟机并挂载安装ISO

这里我使用的配置是3核5G内存30G硬盘，如果使用的是windows10等更新版本的镜像，至少需要4核6G内存40G硬盘。

建议使用比我现在设置的资源更多的CPU和内存(主要是内存)，避免系统卡到崩溃。

如果内存不够用，建议查看本指南的其他实用项目中的添加SWAP项目，自行添加更多虚拟内存。

```shell
# 初始化空 VM
incus init winvm --empty --vm

# 调整根盘大小、CPU、内存
incus config device override winvm root size=30GiB
incus config set winvm limits.cpu=3
incus config set winvm limits.memory=5GiB

# 添加 TPM 设备（Secure Boot/BitLocker 支持）
incus config device add winvm vtpm tpm path=/dev/tpm0

# 挂载安装 ISO，设为第一启动项
incus config device add winvm install disk \
  source=/root/win.incus.iso \
  boot.priority=10
```

## 启动虚拟机并通过浏览器远程访问桌面

安装浏览器访问所需组件

```shell
apt update
apt install -y spice-html5 websockify lsof
```

启动虚拟机

```shell
incus start winvm
```

无问题后启动远程访问的组件

```shell
SERVER_IP=$(hostname -I | awk '{print $1}')
nohup websockify --web /usr/share/spice-html5 6080 --unix-target=/run/incus/winvm/qemu.spice > /var/log/websockify-winvm.log 2>&1 &
echo "SPICE HTML5 console on http://${SERVER_IP}:6080/spice_auto.html"
```

浏览器打开输出提示的地址

首次启动需要按浏览器页面左上角的```Ctrl+Alt+Delete```按钮，重启后在默认的界面按照提示，按回车等待5~10分钟才会正式装载ISO进行实际的安装

最终会显示Zabbly的图标，这个图标在这里转圈圈需要至少2分钟，请耐心等待。

![](images/win1.png)

转圈圈完毕就会进入正常的Win虚拟机安装流程，类比PVE的操作即可。

### 控制台内选盘和安装 {#panel-windows}

![](images/win2.jpg)

![](images/win3.jpg)

先按容量和用途核对新建系统盘。只有提示该盘脱机时，才在左下角打开提示并选择联机。已联机的磁盘可以直接选中。

![](images/wintj.jpg)

![](images/wincf.jpg)

![](images/win4.jpg)

安装完成后，虚拟机会自动重新启动几次更新网络，spice的网页端显示进入用户设置界面，同时后台可使用```incus list```查看到网络被自动附加。

![](images/win5.jpg)

![](images/win7.jpg)

面板创建的实例如果已经从系统盘进入 Windows，直接检查网络即可。下面的命令只适用于手动创建且仍优先从 ISO 启动的示例。确认安装完成后，先核对实例名 `winvm` 和光驱名 `install`。

```shell
incus stop winvm
incus config device remove winvm install
incus start winvm
```

启动后可见如下图(测试访问一个网站)

![](images/win6.jpg)

无需自行进行网络配置，incus将自动分配IPV4地址和连接网络

## 删除远程组件重新启动浏览器映射

如果发现资源没给够等原因需要删虚拟机重新开设，那么需要使用```pkill -f websockify```终止所有的spice信号转发，然后```incus delete -f winvm```强行删除虚拟机。

```shell
lsof -i :6080
```

查询对应端口的PID号是否还存在，确保已完全停止(如果你有多个虚拟机的信号转发，那么最好不要用```pkill```删除所有，用```kill -9```删除对应端口的PID即可)。

## 如果首次启动没过几分钟就崩溃停机了

需要添加CPU直通

```shell
incus config set winvm raw.qemu -- "-cpu host"
```

再次启动虚拟机即可

## 使用的旧的win镜像只有IE浏览器

自行在IE浏览器中输入

```https://www.microsoft.com/zh-cn/edge/download```

进行下载

由于IE浏览器不默认添加证书白名单，会有一系列弹窗，点击添加域名，添加后保存，才能真正进入对应的页面显示下载按钮点击下载

又由于默认老系统没有webview2组件，提示下载需要额外下载安装组件后才能正常使用现代浏览器

<https://learn.microsoft.com/zh-cn/answers/questions/3866296/msvcp140-dll>

某些旧镜像无法运行程序，提示报错MSVCP140这个dll缺失，需要访问上述地址下载安装相应的C++运行时依赖

## 缺点

前端无权限校验，没法设置用户密码

如果需要前端鉴权，那么得使用```Guacamole```添加一些设置来实现，这里就不赘述了

虚拟机这块没有成型的一些交互面板和适配，```spice```太[古老](https://docs.redhat.com/zh-cn/documentation/red_hat_enterprise_linux/9/html/considerations_in_adopting_rhel_9/ref_changes-to-spice_assembly_virtualization)了(虽然有网页端的spice客户端)，官方的面板又不支持rbac使用用户名密码，只能通过证书使用
