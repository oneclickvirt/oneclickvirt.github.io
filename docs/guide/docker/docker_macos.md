---
outline: deep
---

# 在Docker中开设Macos虚拟机

::: tip 通过 OneClickVirt 面板创建
选用 `dockurr/macos` 镜像后，主控会准备持久卷、按实例资源设置虚拟机并检查本机网页入口。打开实例的**网页控制台**查看安装进度。页面可访问时，macOS 可能还在安装。无需重复执行下方独立部署命令或公开查看器端口。
:::

::: details 进入 macOS 恢复环境后怎么选？
已准备好目标卷时，选择 **Reinstall macOS Sonoma**，点 **Continue**。如果没有可用卷，先打开 **Disk Utility** 核对新建空盘的容量和用途。不要抹掉引导盘、安装介质或已有数据的磁盘。不同版本显示的系统名称会变化。

![Sonoma 恢复实测画面，选中 Reinstall macOS Sonoma](./images/sonoma-recovery.webp)

在安装器中核对目标卷名称和容量再继续。下图是选盘步骤，安装仍未完成。

![Sonoma 安装器显示可选的目标卷](./images/sonoma-target.webp)
:::

## 通过dockur开设

原始项目

https://github.com/dockur/macos

## 通过OSX开设

原始项目

https://github.com/sickcodes/Docker-OSX
