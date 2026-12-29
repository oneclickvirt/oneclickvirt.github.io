---
outline: deep
---

# Preface

This page describes the standard (non-customized) workflow. Custom workflows are documented separately.

If your provider or machine is not yet supported, contact [@spiritlhl_bot](https://t.me/spiritlhl_bot); support may be added in a future update.

:::warning
This process modifies host networking. Ensure the host can be reinstalled/recovered at any time and avoid running on hosts with critical data.
:::

Feel free to give the project a ```Star``` for free support!-->[https://github.com/oneclickvirt/pve](https://github.com/oneclickvirt/pve)

## Various requirements

Use the latest stable Debian release whenever possible.

**One-click PVE installation requires a fixed host IPv4 address, either public or private**

The installer can use a public or private IPv4 as the main PVE address for hosts, certificates and the web interface. An address that changes after reboot is unsuitable; a private address must also be reachable from your management network.

The one-click installation script currently targets Debian systems only. Non-Debian systems are not supported through the APT workflow in this project. For other systems, use ISO installation or the manual/custom methods described in the FAQ section.

- System requirements: x86_64 supports Debian 9/10/11/12/13, with Debian 12+ recommended; ARM64 uses Debian/Armbian 12 or 13, and riscv64 uses the Debian 13 PXVIRT track

:::tip
Debian 12+ is recommended. Debian 11 has caused network restart issues on some dedicated servers.
:::

- Hardware requirements: >= 2 CPU cores, >= 2 GB RAM, >= 20 GB disk on ``x86_64`` or ``arm`` architecture
- Hardware requirements for KVM: VM-X or AMD-V support (some VPS and all Dedicated servers support).
- If hardware or system requirements are not met, you can use ```incus``` to batch open LXC containers [Jump](https://github.com/oneclickvirt/incus)

If you use IPv6 tunnels for IPv6 subnet attachment on the host, be sure to add the contents in the corresponding file when PVE is successfully installed but the gateway is not automatically set, and do not add IPv6 tunnels at the very beginning (without installing PVE).

**Warning: If your dedicated server has no IPMI or other remote rescue channel, and you cannot reinstall the system yourself, do not use this script. Ask your provider/technician to perform a manual ISO installation of PVE. Otherwise, you may lose connectivity on hosts that do not support safe hot network changes.**

## Setting up virtual memory (SWAP) (optional, not required)

:::tip
If your host has limited memory and enough free disk, adding swap can reduce OOM risk.
:::

Unit conversion: Enter 1024 to generate 1G SWAP-virtual memory, virtual memory occupies hard disk space.

When the actual memory is not enough, the virtual memory will be automatically used for memory usage, but it will bring high IO usage and CPU performance.

For swap sizing reference, see [this guide](https://github.com/oneclickvirt/ecs/blob/master/README_NEW_USER.md).

| Physical Memory Size | Recommended SWAP Size |
| -------------------- | --------------------- |
| ≤ 2G                | 2x memory size        |
| 2G < memory ≤ 8G    | Equal to physical memory |
| ≥ 8G                | About 8G is sufficient |
| Hibernation needed  | At least equal to physical memory |

The above values are only recommended settings, the actual value according to their own needs, do not blindly copy the value!

Command:

```shell
curl -L https://raw.githubusercontent.com/spiritLHLS/addswap/main/addswap.sh -o addswap.sh && chmod +x addswap.sh && bash addswap.sh
```

## Shared read-only preflight

Before running the PVE project's own check, use the shared preflight to inspect architecture, CPU, memory, disk and `/dev/kvm`:

```bash
curl -fSL https://www.spiritlhl.net/scripts/ocv-host-preflight.py -o ocv-host-preflight.py
python3 ocv-host-preflight.py --profile pve
```

This script is read-only. It does not install PVE or change networking. It does not replace the PVE-specific `check_kernal.sh`, and it cannot determine whether the provider has a remote recovery channel.

## Detecting the environment

- This pre-check must be run before other related scripts. If prerequisites are not met, later PVE scripts may fail.
- Detects local IPv6 network status (informational; install itself does not require IPv6)
- Verifies whether hardware meets minimum requirements
- Detects whether the hardware supports nested KVM virtualization. If KVM is unavailable, VMs can still run with QEMU TCG emulation, but performance will be poor.
- Detects whether the current system environment is suitable for nested KVM usage.
- If nested KVM is unavailable, PVE is usually not recommended; [incus](https://github.com/oneclickvirt/incus) is often a better fit for performance and stability.

Command:

```bash
bash <(curl -sSLk https://raw.githubusercontent.com/oneclickvirt/pve/main/scripts/check_kernal.sh)
```

If you need to update the IPv6 information before querying, then execute the following command before querying

```bash
rm -rf /usr/local/bin/pve_ipv6*
rm -rf /usr/local/bin/pve_check_ipv6*
rm -rf /usr/local/bin/pve_last_ipv6*
```

**Commands to set up the testing environment for executing this project are as follows:**

![图片](images/pve_kvm_1.png)

To perform the above-mentioned query, you only need to use the one-click script below to automatically create a virtual machine. There is no need to manually modify settings on the web interface.

![图片](images/pve_kvm_2.png)

After creating the virtual machines using the subsequent script as mentioned above, it **may** be necessary to manually modify the settings on the web interface. You will need to disable hardware nested virtualization for each respective virtual machine, as shown in the following diagram.

![图片](images/pve_kvm_3.png)

Stop the virtual machine before making modifications. After the modifications are done, you can start the machine to use NOVNC. Failure to close it **may** result in bugs that render this virtual machine unusable.

If you forcibly install PVE to enable KVM, even if the startup fails, you can also disable this option and try to start the virtual machine to see if it works.

The reason for these issues is what was stated above, the host does not support nested virtualized KVMs for acceleration.

:::tip
Please use the "screen" command to suspend execution before launching the virtual machine, in order to avoid prolonged startup times. Unstable SSH connections could lead to interruptions during the intermediate execution.
:::

<br/>
<br/>

## Project image sources and support

- VM images: [pve_kvm_images](https://github.com/oneclickvirt/pve_kvm_images), [kvm_images](https://github.com/oneclickvirt/kvm_images), [macOS](https://github.com/oneclickvirt/macos).
- Container images: [lxc_amd64_images](https://github.com/oneclickvirt/lxc_amd64_images), [pve_lxc_images](https://github.com/oneclickvirt/pve_lxc_images), [lxc_arm_images](https://github.com/oneclickvirt/lxc_arm_images).
- See the relevant creation chapter for image selection and usage; updates are in the [changelog](https://github.com/oneclickvirt/pve/blob/main/CHANGELOG.md).
- For an unsupported provider host, contact [@spiritlhl_bot](https://t.me/spiritlhl_bot); compatibility can be investigated as time permits.
