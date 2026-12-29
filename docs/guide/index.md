---
outline: deep
---

# 虚拟化平台指南

请先阅读[准备工作](./dashboard.md)，确认系统、网络、硬件和基础环境满足要求，再进入具体平台文档。

在 AI 客户端中使用各平台和独立工具，见 [各仓库 Skill 与 MCP](./agent_integrations.md)。

## 可复用的只读预检

多个平台都要重复检查架构、内核、CPU、内存、磁盘、KVM、Docker 或运行时状态。可以先下载统一预检脚本，它只读取本机状态，不安装软件、不加载内核模块、不拉取镜像、不创建实例，也不修改网络：

```bash
curl -fSL https://www.spiritlhl.net/scripts/ocv-host-preflight.py -o ocv-host-preflight.py
python3 ocv-host-preflight.py --profile docker
python3 ocv-host-preflight.py --profile android-redroid
python3 ocv-host-preflight.py --profile ios
```

`--profile` 还支持 `android-emulator`、`pve`、`qemu`、`kubevirt`、`incus`、`lxd`、`podman` 和 `containerd`。退出码 `0` 表示没有硬性失败，`1` 表示至少一项条件不满足。需要接入脚本或面板前置检查时，可以加 `--json` 获取稳定的机器可读结果。预检通过只代表宿主机具备尝试条件，仍需按对应平台指南完成安装和实际启动验收。

## 平台入口

- [OneClickVirt](./oneclickvirt/oneclickvirt_precheck.md)
- [Proxmox VE](./pve/pve_precheck.md)
- [Incus](./incus/incus_precheck.md)
- [Docker](./docker/docker_precheck.md)
- [LXD](./lxd/lxd_precheck.md)
- [Containerd](./containerd/containerd_precheck.md)
- [Podman](./podman/podman_precheck.md)
- [QEMU](./qemu/qemu_precheck.md)
- [KubeVirt](./kubevirt/kubevirt_precheck.md)
- [屏蔽滥用](./block/block_iptables.md)
