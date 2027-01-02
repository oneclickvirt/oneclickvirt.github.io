# Running Windows Virtual Machines in Incus

::: tip Using OneClickVirt
In Incus, the controller uses `distrobuilder`. Prepare the tool and its dependencies on the node. The controller handles repacking the original Windows ISO, sizing the disk, attaching the ISO and starting the VM. For the stock Windows XP SP3 x86 CD, use [Proxmox](../pve/pve_windows). The CD lacks the WIM files required for repacking. Windows 11 also needs virtual TPM support. When the VM is running, open its console to complete installation. [Adjust per-image time limits](../oneclickvirt/oneclickvirt_usage#installer-and-viewer-checks) if the ISO takes longer to prepare. The controller tries to give the system disk higher boot priority than the ISO. Skip to the [disk selection screenshots](#panel-windows). You do not need to publish a separate SPICE port.
:::

## Verify the Incus Driver

Ensure that `incus info` output contains `qemu`, otherwise you cannot create VMs:

```shell
incus info | grep -i driver:
```

If it only shows `lxc`, no need to read the subsequent tutorials, incus drivers don't support opening a VM.

## Prepare the Environment and Patch the Image

Execute the following commands in sequence in the `/root` directory:

```shell
apt update
apt install -y snapd libguestfs-tools wimtools rsync libhivex-bin libwin-hivex-perl genisoimage || apt install -y mkisofs
snap install distrobuilder --classic
# reboot to load some config
reboot
```

Download the image and apply the patch. If you're using a different image, replace the download link accordingly.

(You don't need to download the image that comes with virtio, the original image will suffice)

Windows image download link: https://github.com/ILLKX/Windows

Supported Windows image versions for patching: https://linuxcontainers.org/distrobuilder/docs/latest/tutorials/use/#repack-windows-iso

The following guide will use Windows 2019 as an example:

```shell
curl -sSL https://download.testip.xyz/Windows/zh-cn_windows_server_2019_x64_dvd_19d65722.iso -o win.iso
distrobuilder repack-windows \
  --windows-arch=amd64 \
  win.iso \
  win.incus.iso
```

The patching time depends on when the program adds the drivers needed for booting (it will add one by one until successful).

Some may take a short time, others may take longer, potentially exceeding 10~30 minutes. It's recommended to run this in `screen` or `tmux`.

After patching is complete, you can delete the original image:

```shell
rm -f win.iso
```

## Create the VM and Mount the Installation ISO

Here I'm using a configuration of 3 CPUs, 5GB RAM, and 30GB storage. If you're using Windows 10 or newer versions, you'll need at least 4 CPUs, 6GB RAM, and 40GB storage.

It's recommended to use more CPU and RAM than the resources I have set up now to avoid the system getting stuck to the point of crashing.

If you don't have enough memory, we recommend checking the Add SWAP item in the Other Useful Items section of this guide to add more virtual memory on your own.

```shell
# Initialize empty VM
incus init winvm --empty --vm

# Adjust root disk size, CPU, and memory
incus config device override winvm root size=30GiB
incus config set winvm limits.cpu=3
incus config set winvm limits.memory=5GiB

# Add TPM device (for Secure Boot/BitLocker support)
incus config device add winvm vtpm tpm path=/dev/tpm0

# Mount installation ISO and set as first boot device
incus config device add winvm install disk \
  source=/root/win.incus.iso \
  boot.priority=10
```

## Start the VM and Access the Desktop Remotely via Browser

Install the components needed for browser access:

```shell
apt update
apt install -y spice-html5 websockify lsof
```

Start the VM:

```shell
incus start winvm
```

Start remote access components:

```shell
SERVER_IP=$(hostname -I | awk '{print $1}')
nohup websockify --web /usr/share/spice-html5 6080 --unix-target=/run/incus/winvm/qemu.spice > /var/log/websockify-winvm.log 2>&1 &
echo "SPICE HTML5 console on http://${SERVER_IP}:6080/spice_auto.html"
```

At the first boot, you'll need to press the `Ctrl+Alt+Delete` button in the upper left corner of the browser page. After restarting, follow the prompts on the default interface. You'll need to wait 5-10 minutes for the ISO to be loaded for the actual installation.

Eventually, the Zabbly icon will appear and spin for at least 2 minutes. Please be patient.

![](images/win1.png)

Once the spinning stops, you'll enter the normal Windows VM installation process, similar to PVE operations.

### Choose the disk in Windows Setup {#panel-windows}

![](images/win2.jpg)

![](images/win3.jpg)

Verify the size and purpose of the new system disk. Use the yellow prompt in the lower left to bring it online only if Windows reports it offline. Otherwise select the disk directly.

![](images/wintj.jpg)

![](images/wincf.jpg)

![](images/win4.jpg)

After installation, the VM may reboot several times while network setup is finalized. In the SPICE web console you should see the user setup screen. In parallel, run ```incus list``` to confirm network attachment.

![](images/win5.jpg)

![](images/win7.jpg)

If a VM created by OneClickVirt boots into Windows from disk, go straight to the network check. The commands below apply only to the standalone example with ISO boot priority. Confirm that setup is complete and verify the VM name `winvm` and DVD device `install` first.

```shell
incus stop winvm
incus config device remove winvm install
incus start winvm
```

The following image can be seen after startup (test visit a website)

![](images/win6.jpg)

No need to configure your own network, incus will automatically assign IPv4 addresses and connect to the network.

## Remove the remote component to restart the browser mapping

If you need to delete the VM and recreate it due to resource limitations or other reasons, use `pkill -f websockify` to terminate all SPICE signal forwarding, then `incus delete -f winvm` to forcibly delete the VM.

```shell
lsof -i :6080
```

Check if the PID for the corresponding port still exists to ensure it has completely stopped (if you have signal forwarding for multiple VMs, it's better not to use `pkill` to delete all of them; use `kill -9` to delete the PID for the specific port).

## If it crashes and stops within a few minutes of first startup

Need to add CPU passthrough

```shell
incus config set winvm raw.qemu -- "-cpu host"
```

Just start the virtual machine again

## The old Windows image only includes Internet Explorer.

Manually enter the following URL in IE:
```https://www.microsoft.com/zh-cn/edge/download```
to download the file.

Since IE does not automatically whitelist certificates, multiple pop-ups will appear. Click “Add Domain,” save the changes, and only then will the download button appear on the page.

Additionally, older systems lack the WebView2 component by default. A prompt will appear indicating that this component must be downloaded and installed separately to enable modern browser functionality.

## Disadvantages

The frontend lacks authentication, so you can't set user passwords.

If you need frontend authentication, you'll need to use `Guacamole` with additional settings to implement it, which won't be covered in detail here.

The VM piece doesn't have some well established interactive panels and adaptations, ```spice``` is too [old](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/considerations_in_adopting_rhel_9/index) (although there is a web-based spice client), and the official panels don't support rbac with a username and password and can only be used with certificates.
