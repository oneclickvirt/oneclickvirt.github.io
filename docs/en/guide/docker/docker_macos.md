---
outline: deep
---

# Running macOS Virtual Machines in Docker

::: tip Using OneClickVirt
Choose a `dockurr/macos` image. The controller sets up persistent storage, passes the VM resource settings and checks the local viewer. Open **Web Console** to follow progress. macOS may still be installing. Skip the standalone commands below and keep the viewer port private.
:::

::: details Which option should I choose in macOS Recovery?
If the destination volume is ready, choose **Reinstall macOS Sonoma** and click **Continue**. If no volume is available, open **Disk Utility** first to identify the new blank disk by its size and purpose. Do not erase the boot disk, installation media or an existing data disk. The version name varies.

![Sonoma Recovery with Reinstall macOS Sonoma selected](../../../guide/docker/images/sonoma-recovery.webp)

Check the volume name and capacity before selecting it. The example below shows the selection step, before installation completes.

![Sonoma installer with an available target volume](../../../guide/docker/images/sonoma-target.webp)
:::

## Using Dockur

Original Project:

[https://github.com/dockur/macos](https://github.com/dockur/macos)

## Using Docker-OSX

Original Project:

[https://github.com/sickcodes/Docker-OSX](https://github.com/sickcodes/Docker-OSX)
