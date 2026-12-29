---
outline: deep
---

# Virtualization Platform Guides

Start with [Preparation](./dashboard.md) to confirm that your system, network, hardware, and base environment meet the requirements before moving to a platform-specific guide.

To use individual platforms and tools in an AI client, see [Repository Skills and MCP](./agent_integrations.md).

## Reusable read-only preflight

Several platforms repeat the same architecture, kernel, CPU, memory, disk, KVM, Docker and runtime checks. Download the shared preflight script once and run the profile you plan to use. It only reads local state. It does not install packages, load kernel modules, pull images, create instances or change networking:

```bash
curl -fSL https://www.spiritlhl.net/scripts/ocv-host-preflight.py -o ocv-host-preflight.py
python3 ocv-host-preflight.py --profile docker
python3 ocv-host-preflight.py --profile android-redroid
python3 ocv-host-preflight.py --profile ios
```

`--profile` also accepts `android-emulator`, `pve`, `qemu`, `kubevirt`, `incus`, `lxd`, `podman` and `containerd`. Exit code `0` means no hard failure was found. Exit code `1` means at least one requirement is missing. Add `--json` for stable machine-readable output in a panel or wrapper. A passing preflight only means the host can be attempted. Follow the platform guide for installation and verify an actual guest afterwards.

## Platform Entry Points

- [OneClickVirt](./oneclickvirt/oneclickvirt_precheck.md)
- [Proxmox VE](./pve/pve_precheck.md)
- [Incus](./incus/incus_precheck.md)
- [Docker](./docker/docker_precheck.md)
- [LXD](./lxd/lxd_precheck.md)
- [Containerd](./containerd/containerd_precheck.md)
- [Podman](./podman/podman_precheck.md)
- [QEMU](./qemu/qemu_precheck.md)
- [KubeVirt](./kubevirt/kubevirt_precheck.md)
- [Block Abuse](./block/block_iptables.md)
