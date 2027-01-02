---
outline: deep
---

# Android 虚拟机

::: tip 通过 OneClickVirt 面板创建
主控按镜像准备 SATA 系统盘、网卡、显卡和固件。Android-x86 默认使用 VMware 兼容显卡，部分嵌套环境可用 VESA 兼容菜单。BlissOS 使用 Q35、UEFI 和 VirtIO，只有无头渲染探测通过才启用 VirGL。空盘会回退到 ISO，安装后优先从系统盘引导。部分 BlissOS 16.9.7 镜像支持下方的空盘快速安装。请对照 [Android-x86 分区](#panel-android) 或 [BlissOS 的 EFI 分区](#panel-bliss) 操作，格式化前核对目标盘。
:::

::: details BlissOS 16.9.7 快速安装与引导恢复
适用于 **BlissOS 16.9.7 x86_64（2024-10-11）** 的 **FOSS Generic**、**GApps Generic** 和 **FOSS Go**。PVE 节点有 `xorriso` 和 Python 3 时，主控会校验原版 ISO 的 SHA-256，再生成独立的兼容副本。其他版本、校验不匹配或工具缺失时仍使用原版 ISO。

- **新建空盘**可选 **Quick Install (erase disk, no OTA)**。先核对镜像版本。看到 `Erase the target disk and install BlissOS? (y/n)` 时，输入单个 `y` 或 `Y` 并回车才会进入安装程序。直接回车或输入 `n` 会进入 Live。第二次确认默认选中 **No**。核对设备名并确认整盘可以清空后，再选 **Yes**。安装器使用默认卷标、单系统槽和 Grub2 EFI，写入完成后自动重启。
- **需要双槽 OTA** 时，改选 **Advanced options → Auto Install to specified harddisk**，安装时选择准备 OTA。第二个系统槽会占用额外空间，写入期间请等待安装完成提示。需要自己分区时，请选 **Installation** 并选择 **Grub2 EFI Bootloader**。
- **已有系统**请勿选择 Quick Install 或 Auto Install。保留 SATA 系统盘优先的启动顺序。若系统盘缺少 EFI 引导，兼容光盘检测到首块硬盘第二个 GPT 分区中的标准非 OTA 安装后，会显示 **Boot installed BlissOS 16.9.7**。这项从已有目录读取内核和系统文件，不会写入 EFI 分区。依赖此入口时请保留光盘，修复系统盘引导并验证独立启动后再移除。
- **首次进入桌面**时，如果出现主屏幕应用选择框，可选 **Launcher3 → 仅此一次**。打开设置，再返回主屏幕，确认输入有效。若出现“系统界面无响应”，可先选“等待”。若反复弹窗或重启，请保留系统盘和启动日志，核对 UEFI、显卡及虚拟化加速。启用 OTA 的双槽安装不能使用上面的非 OTA 恢复入口。

![清空空白测试盘前的最终确认，默认选中 No](./images/ocv-bliss-confirm.webp)

![引导已安装系统的选项，仅在检测到对应系统文件时出现](./images/ocv-bliss-recovery.webp)
:::

::: details 怎样把 Android-x86 安装到虚拟磁盘？
先核对虚拟磁盘，再选择安装方式。部分嵌套 KVM 节点能看到下图中的兼容菜单。主控会检查 8.1-r6 或 9.0-r2 标准版 x86_64 ISO 的 SHA-256，用 `xorriso` 生成副本。9.0-r2 还需要节点提供 Python 3。无法生成时继续使用原版 ISO。

- **Live CD – Compatibility graphics (VESA)** 默认进入临时体验。
- **Install (VESA) – Erase disk after confirmation** 用于空白测试盘。它保留兼容显卡参数，可省去手动分区。核对盘符，确认可以删除整盘数据后再选 **Yes**。默认选中 **No**。
- **Installation – Install Android-x86 to harddisk** 用于手动分区。原版菜单也能选择这一项。

![Android-x86 9.0-r2 的兼容启动和安装选项](./images/ocv-android-vesa.webp)

![安装前确认目标盘，默认不清空](./images/ocv-android-confirm.webp)

**9.0-r2 标准版的有线网络**

在采用主控托管 IPv4 NAT 的嵌套 AMD64 节点上，兼容菜单的 VESA 选项保留 `eth0`，并将客体限制为单核，避免启动后重新启用多核导致卡死。新装时保持 `OCV_NET` 配置光盘连接，直到首次启动完成。系统会在空白数据目录中写入主控预留的 IPv4 地址、网关和 DNS。如果缺少配置盘，系统仍可尝试 DHCP。重启时会保留已有设置。安装后请对照 PVE 的 `ipconfig0` 检查地址，再测试端口转发。此模式启用了 ADB 授权检查。请勿将 ADB 的 5555 端口映射到公网。

**能联网但向导停在“正在检查信息”**。先核对客体的 IP、网关、DNS 和系统时间，再测试域名解析及外网访问。Google 登录服务仍可能单独连接失败。如果向导提供“跳过”或“离线设置”，可先完成本地设置，稍后再登录。不要为此重新分区或关闭 ADB 授权。

已有系统若只能看到 `wifi_eth`，可在 GRUB 临时追加 `VIRT_WIFI=0` 测试有线网络。有 DHCP 时请核对实际租约，无 DHCP 时手动设置预留地址。无须为此清空系统盘。

9.0-r2 原版安装器可能把手工追加的 `vga=0x343` 拼到内核文件名后面，引起 GRUB 报错 `Error 15: File not found`。兼容菜单会为新安装生成正确的内核路径。已有系统可先在 GRUB 临时编辑，将 `kernel0x343` 改为 `kernel vga=0x343`，确认有效后再备份并修正系统盘上的 `/grub/menu.lst`。
:::

## 安卓系统镜像下载

Android系统版本9及以前的镜像下载地址：

国际

https://www.fosshub.com/Android-x86.html

https://sourceforge.net/projects/android-x86/files/

国内

https://mirrors.tuna.tsinghua.edu.cn/osdn/android-x86/

Android系统版本10及以后的新镜像下载地址：

https://blissos.org/index.html#download

https://sourceforge.net/projects/blissos-x86/files/Official/

## 虚拟机开设

### 以安卓版本9及以前的镜像开设Android虚拟机

本指南以

https://mirrors.tuna.tsinghua.edu.cn/osdn/android-x86/71931/android-x86_64-9.0-rc2.iso

作为示例进行演示

![1](images/a1.png)

#### 模板设置

开设VMID为```100```的虚拟机选择对应的存储盘

![2](images/a2.png)  

选择安卓镜像，然后```Type```选择```Linux```，```Version```选择含2.6版本的选项

![3](images/a3.png)  

```Graphic card```选择```Vmware compatible```，其他选项选择默认如图所示

![4](images/a4.png)  

磁盘格式选择```SATA```，具体需要分配多大的磁盘自选，推荐至少30G

![5](images/a5.png)  

CPU数量至少2核

如果你的宿主机支持嵌套虚拟化，CPU的类型请选择```host```(经验证无问题)

如果你的宿主机不支持嵌套虚拟化，CPU的类型请选择```qemu64```，同时在模板设置成功后，需要在```Options```中点击```KVM hardware virtualization```取消勾选后再启动虚拟机(不保证后面系统初始化无问题)

![6](images/a6.png)  

内存至少4G内存，填写至少```4096```

![7](images/a7.png)  

绑定的网桥选择```vmbr1```，```Model```选择```VirtIO (paravirtualized)```，取消```Firewall```的勾选

![8](images/a8.png)  

后续点击continue按钮后，模板成功创建出来，需要手动点击启动并进入VNC界面

![9](images/a9.png)  

#### 系统安装 {#panel-android}

进入引导后，选择```Installation```开头的选项

![10](images/a10.png)  

然后需要创建分区写入，这块如果选择不了的话按键盘按钮c，就能选中了

![11](images/a11.png)  

选择不使用GPT格式

![12](images/a12.png)  

显示空白盘后，选择```New```

![13](images/a13.png)  

选择分区类型```Primary```

![14](images/a14.png)  

然后会提示划分多大的空间，默认回车就行，使用全部的空间

![15](images/a15.png)  

然后是选择```Flags```，移动到```Bootable```后，按回车，直到```Flags```下方显示```Boot```

![16](images/a16.png)  

然后移动到```Write```，回车，进行写入

![17](images/a17.png)  

这时候会让你确认是否继续，输入```yes```后回车继续

![18](images/a18.png)  

一段进度条跑过后，回到了最初的菜单，选择```Quit```退出菜单，一切准备就绪了

![19](images/a19.png)  

然后这时候回到了UI界面，使用前面初始化好的盘，选择```OK```按钮回车

![20](images/a20.png)  

文件系统按方向键选择```ext4```类型，选择```OK```按钮回车

![21](images/a21.png)  

确认进行格式化，选择```Yes```按钮回车

![22](images/a22.png)  

确认GRUB引导安装，选择```OK```按钮回车

![23](images/a23.png)  

确认文件系统可读写，选择```OK```按钮回车

![24](images/a24.png)  

跑了一段时间进度条后，显示安装成功，此时选择```Reboot```，选择```OK```按钮回车

![25](images/a25.png)  

然后一段时间后进入安卓LOGO界面

![26](images/a26.png)  

#### 镜像移除

安装器提示完成后，选择重启。面板创建的虚拟机优先从系统盘启动，正常进入系统就跳过本节。

如果每次都回到安装菜单，先检查系统盘、引导方式和启动顺序。确认安装已完成后，正常关机，在 PVE 的 **硬件** 中核对虚拟机和光驱文件名，仅弹出安装 ISO，再启动这台虚拟机。

![ar](images/ar.png)

#### 系统初始化

初始化界面选择语言，然后点击确定按钮

![27](images/a27.png)  

此时回尝试连接WIFI，由于本项目安装的PVE是完全的静态网络配置，直接跳过，稍后再进行设置

![31](images/a31.png)  

点击下一步按钮确认设置时间

![32](images/a32.png)  

点击取消屏幕保护，确认仍然跳过

![33](images/a33.png)  

首次启动可能长时间黑屏。先检查控制台、CPU 和磁盘活动。正在写盘时请继续等待。

选择```Quickstep```

![34](images/a34.png)

#### 网络设置

网络正常就跳过。使用托管 IPv4 NAT 时，以实例分配的地址、前缀和网关为准，可在 PVE 的 `ipconfig0` 中核对。以下为示例。

进入桌面，此时需要开始设置网络，左上角点击设置图标

![35](images/a35.png)  

出现下拉框，点击按住下拉

![36](images/a36.png)  

点击齿轮按钮

![37](images/a37.png)  

进入```网络和互联网```设置

![38](images/a38.png)  

左键双击```WIFI```

![39](images/a39.png)  

修改目前识别到的```VirtWIFI```，右键点击出现选择框后，点击```修改网络```

![40](images/a40.png)  

出现高级选项，点击打开隐藏的选项

![41](images/a41.png)  

如图进行对应的网络设置

填写实际分配的 IPv4 地址。若输入框要求 CIDR，在地址后加上前缀长度，例如 `/24`。

子网掩码 ```24```

默认网关 ```172.16.1.1```

DNS 填写节点可用的解析服务器地址。

然后点击保存按钮

![42](images/a42.png)  

此时出来后可能仍然未应用设置，点击关闭WIFI后，再启用WIFI，应该就会显示已连接

![43](images/a43.png)  

然后退出到主界面，点击谷歌浏览器，尝试打开一个网页

![44](images/a44.png)  

可以看到打开本指南的网址无问题，证明网络已联通

![45](images/a45.png)

### 以安卓版本10及以后的新镜像开设Android虚拟机

本指南以

https://psychz.dl.sourceforge.net/project/blissos-x86/Official/BlissOS15/Gapps/Generic/Bliss-v15.9.2-x86_64-OFFICIAL-gapps-20241012.iso?viasf=1

作为示例进行演示

![1](images/b1.png)  

#### 模板设置

宿主机需要先执行以下命令安装图形环境依赖

```shell
apt install libgl1 libegl1 -y
```

然后开始创建虚拟机，点击右上角的```Create VM```按钮，填写```VMID```、```Name```、```Resource Pool```
  
![2](images/b2.png)  

选择安卓镜像，然后```Type```选择```Linux```，```Version```选择含2.6版本的选项

![3](images/b3.png)  

如果宿主机本身携带有GPU，那么```Graphic card```选择```VirGL GPU```。

如果宿主机本身不携带GPU，那么```Graphic card```选择```VirtIO```或```Vmware compatible```。

```Machine```选择```q35```，```BIOS```选择```OVMF (UEFI)```启动，```EFI Storage```选择```local```。

![4](images/b4.png)  

磁盘格式选择```SATA```，具体需要分配多大的磁盘自选，推荐至少30G

![5](images/b5.png)  

CPU数量至少2核

如果你的宿主机支持嵌套虚拟化，CPU的类型请选择```host```(经验证无问题)

如果你的宿主机不支持嵌套虚拟化，CPU的类型请选择```qemu64```，同时在模板设置成功后，需要在```Options```中点击```KVM hardware virtualization```取消勾选后再启动虚拟机(不保证后面系统初始化无问题)

![6](images/b6.png)  

内存至少4G内存，填写至少```4096```

![7](images/b7.png)  

绑定的网桥选择```vmbr1```，```Model```选择```VirtIO (paravirtualized)```，取消```Firewall```的勾选

![8](images/b8.png)  

后续点击continue按钮后，模板成功创建出来，需要手动点击启动并进入VNC界面。

#### 系统安装 {#panel-bliss}

进入引导后，选择```Installation```结尾的选项

![9](images/b9.png)

然后需要创建分区写入，这块如果选择不了的话按键盘按钮c，就能选中了。

![10](images/b10.png)  

选择不使用GPT格式，依然使用cfdisk格式。

![11](images/b11.png)  

显示格式选择框，选择```gpt```。

![12](images/b12.png)   

显示空白盘后，选择```New```。

![13](images/b13.png) 

因为要划分EFI分区，这个盘需要修改大小，不能使用默认大小，数字改成1就行，分配1G硬盘，然后按回车。

![14](images/b14.png)  

然后回到了菜单栏，按方向键选择```Type```，然后回车，给分区选择格式类型

![15](images/b15.png)  

按方向键选择第一个选项```EFI System```，然后回车

![16](images/b16.png)  

此时回到菜单栏，页面上半部分就能看到具体的分区大小和格式

![17](images/b17.png)  

然后按下方向键，选择下一行空白的分区

![18](images/b18.png)  

菜单栏选择```New```，然后回车

![19](images/b19.png)  

这块需要填写分区大小，此时对照右上角选中的空白分区大小一致即可，然后回车。

![20](images/b20.png)  

回到菜单栏，选择```Write```，回车，写入分区。

![21](images/b21.png)

会提示你输入```yes```进行确认，输入后回车。

![22](images/b22.png)  

然后一段进度条跑过，应该会回到菜单栏，选择```Quit```退出菜单，一切准备就绪了

![23](images/b23.png)  

然后这时候回到了UI界面，使用前面初始化好的1GB大小的盘，选择```OK```按钮回车。

![24](images/b24.png)  

文件系统按方向键选择```fat32```类型，选择```OK```按钮回车

![25](images/b25.png)  

确认不修改名字，选择```OK```按钮回车

![26](images/b26.png)  

确认进行格式化，选择```Yes```按钮回车

![27](images/b27.png)  

然后回到最初的UI栏，选择第二块不是1GB大小的分区，选择```OK```按钮回车

![28](images/b28.png)  

文件系统按方向键选择```ext4```类型，选择```OK```按钮回车

![29](images/b29.png)  

确认不修改名字，选择```OK```按钮回车

![30](images/b30.png)  

确认进行格式化，选择```Yes```按钮回车

![31](images/b31.png)  

默认不使用额外空间更新，选择```No```按钮回车

![32](images/b32.png)  

确认```GRUB2 EFI BootLoader```，选择```OK```按钮回车

![33](images/b33.png)  

跑了一段时间进度条后，显示安装成功，此时选择```Reboot```，选择```OK```按钮回车。

![34](images/b34.png)  

#### 系统初始化

然后一段时间后进入LOGO界面。

![35](images/b35.png)  

再过一段时间，应该就会进入初始的安卓界面了，能看到弹窗和时间，按住左键上划

![36](images/b36.png)  

会出现主屏幕应用的选择，选择```Quickstep```

首次启动可能长时间黑屏。先检查控制台、CPU 和磁盘活动。正在写盘时请继续等待。

![37](images/b37.png)  

#### 镜像移除

安装器提示完成后，选择重启。面板创建的虚拟机优先从系统盘启动，正常进入系统就跳过本节。

如果每次都回到安装菜单，先检查系统盘、引导方式和启动顺序。确认安装已完成后，正常关机，在 PVE 的 **硬件** 中核对虚拟机和光驱文件名，仅弹出安装 ISO，再启动这台虚拟机。

![br](images/br.png)

#### 网络设置

网络正常就跳过。使用托管 IPv4 NAT 时，以实例分配的地址、前缀和网关为准，可在 PVE 的 `ipconfig0` 中核对。以下为示例。

进入桌面，此时需要开始设置网络，图示位置按住左键，上划

![38](images/b38.png)  

弹出一堆应用，在里面找到那个叫做```Bliss Ethernet Manager```的应用，点击并打开

![39](images/b39.png)  

```IP Assignment```点击打开，选择```Static```类型，点击OK按钮确认

![40](images/b40.png)  

填写实际分配的 IPv4 地址。若输入框要求 CIDR，在地址后加上前缀长度，例如 `/24`。

![41](images/b41.png)  

```Gateway Address```点击打开，填入```172.16.1.1```，点击OK按钮确认

![42](images/b42.png)  

```DNS Address```点击打开，填入```8.8.8.8```，点击OK按钮确认

![43](images/b43.png)  

然后在应用界面中，点击```Interface Up```和```Refresh```，然后键盘按```exit```键退出程序

![44](images/b44.png)  

主界面中打开浏览器，验证网络是否畅通

![45](images/b45.png)  

可以看到打开本指南无问题，网络畅通

![46](images/b46.png)
