---
outline: deep
---

# Android Virtual Machine

::: tip Using OneClickVirt
The controller prepares the SATA disk, NIC, graphics and firmware. Android-x86 defaults to VMware-compatible video. Selected nested installations offer a VESA menu. BlissOS uses Q35, UEFI and VirtIO, with VirGL only after a successful headless rendering probe. An empty disk falls back to the ISO. For supported BlissOS 16.9.7 images on a blank disk, see Quick Install below. Follow the [Android-x86 partitioning](#panel-android) or [BlissOS EFI partition](#panel-bliss) screenshots and verify the target before formatting.
:::

::: details BlissOS 16.9.7 quick installation and boot recovery
Quick Install supports three **BlissOS 16.9.7 x86_64** builds dated **2024-10-11**. Choose **FOSS Generic**, **GApps Generic** or **FOSS Go**. On a PVE node with `xorriso` and Python 3, the controller checks the original ISO’s SHA-256 and creates a separate copy. It keeps the original ISO for other builds, a checksum mismatch or missing tools.

- **For a new blank disk**, select **Quick Install (erase disk, no OTA)**. Check the image version first. At `Erase the target disk and install BlissOS? (y/n)`, type a single `y` or `Y` and press Enter to start the installer. Pressing Enter alone or typing `n` opens Live mode. The second prompt defaults to **No**. Check the device name and select **Yes** only if you can erase the entire disk. The installer uses the default volume label, one system slot and Grub2 EFI, then restarts automatically.
- **For dual-slot OTA updates**, choose **Advanced options → Auto Install to specified harddisk** and opt into OTA preparation. The second slot requires additional disk space. Wait for the installer to confirm completion. For manual partitioning, choose **Installation** and select **Grub2 EFI Bootloader**.
- **Existing installation**. Avoid both Quick Install and Auto Install. Keep the SATA disk first in the boot order. If the EFI loader is missing, the prepared DVD offers **Boot installed BlissOS 16.9.7** when it finds a standard non-OTA installation on the second GPT partition of the first disk. This entry loads the installed kernel and system files without writing to the EFI partition. Leave the DVD attached until you repair the bootloader and verify the disk boots on its own.
- **First desktop launch**. If Android asks for a Home app, choose **Launcher3 → Just once**. Open Settings and return Home to check input. If System UI stops responding, try **Wait**. If the dialog or reboot keeps recurring, keep the disk and boot logs and check UEFI, graphics and hardware acceleration. The non-OTA recovery entry above cannot load an A/B installation.

![The final disk erase confirmation defaults to No](../../../guide/pve/images/ocv-bliss-confirm.webp)

![Recovery entry shown only when the installed files are present](../../../guide/pve/images/ocv-bliss-recovery.webp)
:::

::: details How do I install Android-x86 instead of starting a live session?
Check which virtual disk you want to use. On nested KVM hosts, the controller verifies the SHA-256 of the standard 8.1-r6 or 9.0-r2 x86_64 ISO and uses `xorriso` to build a separate copy. Version 9.0-r2 also requires Python 3 on the host. If preparation fails, the original ISO stays available.

- **Live CD – Compatibility graphics (VESA)** starts a temporary session by default.
- **Install (VESA) – Erase disk after confirmation** partitions a blank disk and preserves the graphics settings. Check the drive name. Select **Yes** only if you can erase the entire disk. **No** is selected by default.
- **Installation – Install Android-x86 to harddisk** lets you partition the disk manually. This option also appears in the original menu.

![Android-x86 9.0-r2 compatibility boot and install options](../../../guide/pve/images/ocv-android-vesa.webp)

![Review the destination disk before confirming](../../../guide/pve/images/ocv-android-confirm.webp)

**Wired networking for the standard 9.0-r2 ISO**

On nested AMD64 nodes using controller-managed IPv4 NAT, the VESA entries keep the interface named `eth0` and limit the guest to one CPU to avoid hangs when Android brings additional cores online. Leave the `OCV_NET` CD attached through the first boot of a new installation. A blank data directory receives the reserved IPv4 address, gateway and DNS servers. Without the CD, the guest can still try DHCP. Later boots preserve existing settings. Compare the address with PVE’s `ipconfig0` before testing port forwarding. These entries require ADB authorization. Keep ADB port 5555 off the public internet.

**Setup gets stuck at “Checking info” despite a working network.** Check the guest IP address, gateway, DNS and clock, then test name resolution and internet access. Google sign-in may still fail separately. If the wizard offers **Skip** or **Set up offline**, finish local setup and sign in later. Keep the partitions and ADB authorization intact.

If an existing system only shows `wifi_eth`, try adding `VIRT_WIFI=0` to the GRUB entry for one boot. Check the DHCP lease if available or configure the reserved address manually. Leave the existing disk intact.

Adding `vga=0x343` by hand to the original 9.0-r2 installer can cause GRUB to report `Error 15: File not found`. The compatibility installer keeps the kernel path and video mode separate. On an existing disk, try editing the GRUB entry for one boot. Replace `kernel0x343` with `kernel vga=0x343`. If that works, back up and correct `/grub/menu.lst` on the system disk.
:::

## Android System Image Download

Download links for Android system version 9 and earlier:

https://www.fosshub.com/Android-x86.html

https://sourceforge.net/projects/android-x86/files/

Download links for Android system version 10 and later:

https://blissos.org/index.html#download

https://sourceforge.net/projects/blissos-x86/files/Official/

## Virtual Machine Setup

### Setting up an Android Virtual Machine with version 9 and earlier images

This guide demonstrates using:

https://sourceforge.net/projects/android-x86/files/Release%209.0/android-x86_64-9.0-rc2.iso/download

as an example

![1](images/a1.png)

#### Template Configuration

Create a virtual machine with VMID ```100``` and select the corresponding storage disk

![2](images/a2.png)  

Select the Android image, then choose ```Linux``` for ```Type``` and choose an option with version 2.6 for ```Version```

![3](images/a3.png)  

Select ```Vmware compatible``` for ```Graphic card```, other options are default as shown

![4](images/a4.png)  

Choose ```SATA``` for disk format, allocate at least 30GB of disk space (size can be chosen based on your needs)

![5](images/a5.png)  

CPU count should be at least 2 cores

If your host machine supports nested virtualization, choose ```host``` for CPU type (verified to work)

If your host machine doesn't support nested virtualization, choose ```qemu64``` for CPU type, and after creating the template, go to ```Options``` and uncheck ```KVM hardware virtualization``` before starting the virtual machine (no guarantee that system initialization will work properly)

![6](images/a6.png)  

Memory should be at least 4GB, enter at least ```4096```

![7](images/a7.png)  

Select ```vmbr1``` for the network bridge, choose ```VirtIO (paravirtualized)``` for ```Model```, and uncheck ```Firewall```

![8](images/a8.png)  

After clicking the continue button, the template is successfully created. You need to manually start it and enter the VNC interface

![9](images/a9.png)  

#### System Installation {#panel-android}

After entering the boot menu, select the option starting with ```Installation```

![10](images/a10.png)  

Then you need to create disk partitions. If you can't select it, press the keyboard button 'c' to select it

![11](images/a11.png)  

Choose not to use GPT format

![12](images/a12.png)  

When the empty disk is displayed, select ```New```

![13](images/a13.png)  

Select partition type ```Primary```

![14](images/a14.png)  

Then you'll be prompted to specify the size of the space. Just press Enter to use all available space

![15](images/a15.png)  

Then select ```Flags```, move to ```Bootable```, press Enter until ```Boot``` appears under ```Flags```

![16](images/a16.png)  

Then move to ```Write``` and press Enter to write changes

![17](images/a17.png)  

You'll be asked to confirm whether to continue. Type ```yes``` and press Enter to continue

![18](images/a18.png)  

After a progress bar completes, you'll return to the initial menu. Select ```Quit``` to exit the menu, everything is now ready

![19](images/a19.png)  

Then you'll return to the UI interface. Use the previously initialized disk and select the ```OK``` button

![20](images/a20.png)  

Use the arrow keys to select ```ext4``` file system type, then select the ```OK``` button

![21](images/a21.png)  

Confirm formatting by selecting the ```Yes``` button

![22](images/a22.png)  

Confirm GRUB boot installation by selecting the ```OK``` button

![23](images/a23.png)  

Confirm the file system is readable and writable by selecting the ```OK``` button

![24](images/a24.png)  

After a progress bar runs for some time, it will show that installation was successful. Select ```Reboot``` and the ```OK``` button

![25](images/a25.png)  

After a while, you'll enter the Android logo screen

![26](images/a26.png)  

#### Removing the Image

Restart when the installer reports completion. VMs created by OneClickVirt try the system disk first. Skip this section if the installed system boots.

If the installation menu keeps returning, check the system disk, boot mode and boot order. Once installation is complete, shut down normally. Verify the VM and CD filename under **Hardware** in PVE, eject only the installer ISO, then start the same VM.

![ar](images/ar.png)

#### System Initialization

In the initialization interface, select the language and click the confirm button

![27](images/a27.png)  

It will try to connect to WiFi. Since our PVE installation uses a completely static network configuration, just skip this and set it up later

![31](images/a31.png)  

Click the next button to confirm the time settings

![32](images/a32.png)  

Click to cancel screen protection, confirm to skip again

![33](images/a33.png)  

The first boot can leave the display blank for several minutes. Check the console, CPU and disk activity. Wait while the installer is still writing to disk.

Select ```Quickstep```

![34](images/a34.png)

#### Network Settings

Skip this step if networking works. For managed IPv4 NAT, use the assigned address, prefix and gateway recorded in PVE’s `ipconfig0`. The screenshots show an example.

After entering the desktop, you need to set up the network. Click the settings icon in the upper left corner

![35](images/a35.png)  

A dropdown appears, click and hold to pull down

![36](images/a36.png)  

Click the gear button

![37](images/a37.png)  

Enter ```Network & Internet``` settings

![38](images/a38.png)  

Double-click ```WIFI``` with the left mouse button

![39](images/a39.png)  

Modify the detected ```VirtWIFI```. Right-click to bring up the selection box, then click ```Modify network```

![40](images/a40.png)  

Advanced options appear, click to open hidden options

![41](images/a41.png)  

Configure the network settings as shown

Enter the assigned IPv4 address. If the field expects CIDR, append the prefix length, for example `/24`.

Subnet mask ```24```

Default gateway ```172.16.1.1```

Use a DNS resolver reachable from the node.

Then click the save button

![42](images/a42.png)  

At this point, the settings may still not be applied. Turn off WiFi and then turn it back on, it should then show as connected

![43](images/a43.png)  

Then exit to the main interface, click on Google Chrome, and try to open a webpage

![44](images/a44.png)  

You can see that opening this guide's URL works without problems, proving that the network is connected

![45](images/a45.png)

### Setting up an Android Virtual Machine with version 10 and later images

This guide demonstrates using:

https://psychz.dl.sourceforge.net/project/blissos-x86/Official/BlissOS15/Gapps/Generic/Bliss-v15.9.2-x86_64-OFFICIAL-gapps-20241012.iso?viasf=1

as an example

![1](images/b1.png)  

#### Template Configuration

The host machine needs to execute the following command to install graphics environment dependencies

```shell
apt install libgl1 libegl1 -y
```

Then start creating the virtual machine by clicking the ```Create VM``` button in the upper right corner. Fill in ```VMID```, ```Name```, ```Resource Pool```
  
![2](images/b2.png)  

Select the Android image, then choose ```Linux``` for ```Type``` and an option with version 2.6 for ```Version```

![3](images/b3.png)  

If the host machine has a GPU, select ```VirGL GPU``` for ```Graphic card```.

If the host machine doesn't have a GPU, select ```VirtIO``` or ```Vmware compatible``` for ```Graphic card```.

Select ```q35``` for ```Machine```, select ```OVMF (UEFI)``` for ```BIOS```, and select ```local``` for ```EFI Storage```.

![4](images/b4.png)  

Choose ```SATA``` for disk format. How much disk space to allocate is up to you, but at least 30GB is recommended

![5](images/b5.png)  

CPU count should be at least 2 cores

If your host machine supports nested virtualization, choose ```host``` for CPU type (verified to work)

If your host machine doesn't support nested virtualization, choose ```qemu64``` for CPU type, and after creating the template, go to ```Options``` and uncheck ```KVM hardware virtualization``` before starting the virtual machine (no guarantee that system initialization will work properly)

![6](images/b6.png)  

Memory should be at least 4GB, enter at least ```4096```

![7](images/b7.png)  

Select ```vmbr1``` for the network bridge, choose ```VirtIO (paravirtualized)``` for ```Model```, and uncheck ```Firewall```

![8](images/b8.png)  

After clicking the continue button, the template is successfully created. You need to manually start it and enter the VNC interface.

#### System Installation {#panel-bliss}

After entering the boot menu, select the option ending with ```Installation```

![9](images/b9.png)

Then you need to create disk partitions. If you can't select it, press the keyboard button 'c' to select it.

![10](images/b10.png)  

Choose not to use GPT format, continue using cfdisk format.

![11](images/b11.png)  

When the format selection box appears, select ```gpt```.

![12](images/b12.png)   

When the empty disk is displayed, select ```New```.

![13](images/b13.png) 

Because you need to create an EFI partition, you need to change the size rather than using the default. Change the number to 1 to allocate 1GB of disk space, then press Enter.

![14](images/b14.png)  

Then you'll return to the menu bar. Use the arrow keys to select ```Type```, then press Enter to choose the format type for the partition

![15](images/b15.png)  

Use the arrow keys to select the first option ```EFI System```, then press Enter

![16](images/b16.png)  

Now you're back at the menu bar. In the upper half of the page, you can see the specific partition size and format

![17](images/b17.png)  

Then press the down arrow key to select the next empty partition line

![18](images/b18.png)  

Select ```New``` from the menu bar, then press Enter

![19](images/b19.png)  

Here you need to fill in the partition size. Match it with the empty partition size shown in the upper right corner, then press Enter.

![20](images/b20.png)  

Return to the menu bar, select ```Write```, press Enter to write the partition.

![21](images/b21.png)

You'll be prompted to enter ```yes``` to confirm. Enter it and press Enter.

![22](images/b22.png)  

After a progress bar runs, you should return to the menu bar. Select ```Quit``` to exit the menu, everything is now ready

![23](images/b23.png)  

Then you'll return to the UI interface. Use the previously initialized 1GB disk and select the ```OK``` button

![24](images/b24.png)  

Use the arrow keys to select ```fat32``` file system type, then select the ```OK``` button

![25](images/b25.png)  

Confirm not to modify the name by selecting the ```OK``` button

![26](images/b26.png)  

Confirm formatting by selecting the ```Yes``` button

![27](images/b27.png)  

Then you'll return to the initial UI bar. Select the second partition that is not 1GB in size and select the ```OK``` button

![28](images/b28.png)  

Use the arrow keys to select ```ext4``` file system type, then select the ```OK``` button

![29](images/b29.png)  

Confirm not to modify the name by selecting the ```OK``` button

![30](images/b30.png)  

Confirm formatting by selecting the ```Yes``` button

![31](images/b31.png)  

Choose not to use extra space for updates by selecting the ```No``` button

![32](images/b32.png)  

Confirm ```GRUB2 EFI BootLoader``` by selecting the ```OK``` button

![33](images/b33.png)  

After a progress bar runs for some time, it will show that installation was successful. Select ```Reboot``` and the ```OK``` button.

![34](images/b34.png)  

#### System Initialization

After a while, you'll enter the logo screen.

![35](images/b35.png)  

After some more time, you should enter the initial Android interface. You'll see a popup and the time. Hold the left mouse button and swipe up

![36](images/b36.png)  

The main screen application selection will appear. Select ```Quickstep```

The first boot can leave the display blank for several minutes. Check the console, CPU and disk activity. Wait while the installer is still writing to disk.

![37](images/b37.png)  

#### Removing the Image

Restart when the installer reports completion. VMs created by OneClickVirt try the system disk first. Skip this section if the installed system boots.

If the installation menu keeps returning, check the system disk, boot mode and boot order. Once installation is complete, shut down normally. Verify the VM and CD filename under **Hardware** in PVE, eject only the installer ISO, then start the same VM.

![br](images/br.png)

#### Network Settings

Skip this step if networking works. For managed IPv4 NAT, use the assigned address, prefix and gateway recorded in PVE’s `ipconfig0`. The screenshots show an example.

After entering the desktop, you need to set up the network. Hold the left mouse button in the indicated position and swipe up

![38](images/b38.png)  

A bunch of applications will pop up. Find the one called ```Bliss Ethernet Manager``` and click to open it

![39](images/b39.png)  

Click to open ```IP Assignment```, select ```Static``` type, click the OK button to confirm

![40](images/b40.png)  

Enter the assigned IPv4 address. If the field expects CIDR, append the prefix length, for example `/24`.

![41](images/b41.png)  

Click to open ```Gateway Address```, enter ```172.16.1.1```, click the OK button to confirm

![42](images/b42.png)  

Click to open ```DNS Address```, enter ```8.8.8.8```, click the OK button to confirm

![43](images/b43.png)  

Then in the application interface, click ```Interface Up``` and ```Refresh```, then press the ```exit``` key on the keyboard to exit the program

![44](images/b44.png)  

Open the browser in the main interface to verify that the network is working properly

![45](images/b45.png)  

You can see that opening this guide works without problems, the network is functioning

![46](images/b46.png)
