---
outline: deep
description: Choose ReDroid with ws-scrcpy or Docker-Android with noVNC based on your server's architecture, Binder support, and KVM access.
---

# Use Android in a browser {#running-android-virtual-machine-in-docker}

Android runs on a server with [Docker](./docker_install) installed. Your browser displays the screen and sends mouse, keyboard, and touch input. Choose one setup based on the host.

::: tip Using OneClickVirt
New Android images are inactive by default. Ask an administrator to search for `android` in **System Images** and select **Activate** for the version matching your node type and architecture.

Choose a ReDroid or Docker-Android image. The controller sets up isolated Binder devices and a viewer for ReDroid or checks KVM and starts noVNC for the emulator. After two successful checks of the viewer, boot signal and foreground window, open **Web Console**. The commands below are for standalone deployments.

The controller starts the bundled scrcpy service after Android boots, even before you open the viewer. In **Web Console**, if you see the device list, select **H264 Converter** for your device to see its desktop. The controller reads the display ID and resolution from scrcpy over WebSocket. If Android restarts its system service during startup, the controller checks the process identity and start time before attempting to reconnect a stale bundled server up to twice. It waits if an Android system process, the launcher or System UI crashed or stopped responding within the last 90 seconds. The page can load before video is ready. Keep ports 5555 and 8886 private. Custom viewers do not require the bundled streaming protocol.

The guest boot limit defaults to 1,800 seconds for both ReDroid 16.0.0 tags and 180 seconds for other ReDroid tags. You can change it in **System Images**. Open Settings and return Home to check that the display updates and touch input works.

The Docker-Android profile in the panel requires x86_64, working KVM, at least 8 vCPUs, 12 GiB of RAM and 16 GiB of disk space. For slower emulators, adjust the image’s **guest boot timeout** in seconds. The default is 1,800 seconds. The built-in `emulator_9.0` image starts with 3,600 seconds for data encryption and app optimization. Entering `0` restores the provider default. The controller sets the interval of the image’s built-in startup checks and independently checks the launcher and noVNC until the deadline.

If noVNC responds but the only local emulator in the container stays `offline`, the controller retries the ADB connection up to twice within the same timeout. You can leave the task running. The desktop and viewer must still pass two consecutive checks.

New Docker-Android containers get a fresh temporary directory on each start. The controller keeps the emulator data volume, checks for stale locks and verifies the VNC greeting. A working noVNC page alone cannot pass the display check.
:::

::: details How do I check that the Android desktop responds?
On the ReDroid screen below, open **Gallery**, then select the round Home button at the bottom. This works even with an empty gallery. On other versions, try opening Settings and returning home. If only the noVNC background or boot animation appears, wait for Android to start. There is no need to install a second viewer.

![ReDroid home screen with Gallery and the bottom navigation bar](../../../guide/docker/images/redroid-home.webp)
:::

::: details What if a second dialog appears under the Docker-Android fullscreen tip?
**Viewing full screen** appears the first time Android enters fullscreen mode. In an open console, select **Got it** to see what is underneath. If **System UI isn't responding** appears, try **Wait**. Once the launcher responds, swipe up, open **Settings** and return to the Home Screen to check touch input.

| Fullscreen tip | Wait for System UI | Open Settings after recovery |
| --- | --- | --- |
| ![Android 12 fullscreen tip covering a System UI dialog](../../../guide/docker/images/android-overlay.webp) | ![Wait below Close app in the System UI dialog](../../../guide/docker/images/android-wait.webp) | ![Settings opened from the app drawer after recovery](../../../guide/docker/images/android-settings.webp) |

**The panel cannot open the console while the instance is being created.** The screenshots above show an open noVNC session. If a crash or app timeout dialog is still behind the tip during first boot, the controller keeps checking without pressing any buttons. Wait for the task to finish before trying again. For repeated timeouts, check host load, KVM and available memory first. Extend the guest boot timeout for that image only if startup is still progressing.

A node administrator who needs to see the screen during creation can run `docker port CONTAINER_NAME 6080/tcp` on the Docker host. Verify the container name and the `127.0.0.1` binding. In the [SSH tunnel example below](#docker-android), replace only the **last** `6080` in the forwarding rule with the mapped port. Keep the local browser address unchanged and close the tunnel after the check. Do not run the container creation command again or expose the port publicly.
:::

## Standalone deployment options

| Host | Deployment | Browser access |
| --- | --- | --- |
| x86_64 or ARM64 Linux with Android Binder support, no KVM required | [ReDroid container + ws-scrcpy](#one-click-deployment) | Nginx sign-in page on port `80` by default |
| x86_64 Ubuntu with access to `/dev/kvm` | [Docker-Android emulator + noVNC](#docker-android) | Local port `6080` |

For iOS, see the [iDroid deployment guide](./docker_ios).

## Deploy ReDroid with the one-click script {#one-click-deployment}

[ReDroid](https://github.com/remote-android/redroid-doc) uses the host kernel. [ws-scrcpy](https://github.com/NetrisTV/ws-scrcpy) connects to Android over ADB and provides the web console. A VPS without nested virtualization can run this setup if the provider allows the required kernel modules and privileged containers.

Use a dedicated Ubuntu host with IPv4. Allow at least one CPU core, 2 GB RAM, and 15 GB of disk space for older Android releases. Newer releases need more resources. The script checks binderfs and tries to load `binder_linux` when needed. ReDroid uses memfd. Version 16 also needs ashmem compatibility. Choose an `_64only` image on ARM64 hosts without 32-bit support. See [ReDroid’s kernel requirements](https://github.com/remote-android/redroid-doc/tree/master/deploy).

::: warning Restrict access before installation
The [setup script](https://github.com/oneclickvirt/docker/blob/main/scripts/oneandroid.sh) runs a privileged Android container. New installations bind ADB (`5555`) and ws-scrcpy (`8000`) to `127.0.0.1`. For older installations check `docker port android` and `ss -lnt` and block external access to both ports in your cloud firewall. Nginx authentication covers only the proxy endpoint, which uses plain HTTP by default. Connect over a trusted private network or VPN. Configure HTTPS and access controls before allowing public access.
:::

### Install and sign in

Run the following as root. The script creates `android` and its viewer `ocv-scrcpy-android` in the same network namespace. Install one pair per host. Check that Nginx can use port `80` and load `/etc/nginx/conf.d/*.conf`. Check ownership and back up any old `ws-scrcpy.service` or `reverse-proxy` site before migration. The script leaves these in place.

```shell
curl -fsSL https://raw.githubusercontent.com/oneclickvirt/docker/main/scripts/create_android.sh -o create_android.sh && bash create_android.sh
```

1. Enter the **number** next to the desired Android image. Leave it blank for `8.1.0-latest`. The default web username is `onea`. Leave the password blank to generate a random one. For unattended setup, use `noninteractive=true` and set `ANDROID_WEB_PASSWORD` to supply a password.
2. The viewer runs in Docker without a host Node.js installation or reboot. The boot check waits up to 1,800 seconds for both ReDroid 16.0.0 tags and 180 seconds for other tags. Two consecutive checks must confirm Android startup, HTTP access and a valid display response. Nginx must then reject anonymous requests and accept valid credentials. On a slow host run `ANDROID_BOOT_TIMEOUT_SECONDS=600 bash create_android.sh`.
3. To use a domain, point its A record to the server's IPv4 address before answering `yes` at the domain prompt. Leave the prompt blank to use the IP address. Open `http://SERVER_IPV4/` or `http://YOUR_DOMAIN/`, sign in with the credentials from the next step, and select **H264 Converter** in the device list.
4. To retrieve the credentials, run `cat /root/android_info` on the server. Keep this file private as it contains the password in plain text.

### Install an APK file {#install-the-apk-file}

Click **list files** in the device list, open `/storage/emulated/0/Download`, drag in the APK, and wait for the upload to finish. Return to Android, open the Downloads folder in the file manager, and tap the APK to confirm installation.

### Restart, troubleshoot, or remove ReDroid

Both containers use `unless-stopped`. Stop the viewer first and start Android first. Run these checks on the Docker host.

```shell
docker port android
docker logs --tail 50 android
docker logs --tail 50 ocv-scrcpy-android
docker exec ocv-scrcpy-android adb devices
nginx -t
```

- The script checks Android boot completion and the local viewer. Correct any public ADB mappings first. For `401` check credentials, and for `502` check viewer logs. A custom reverse proxy must forward WebSocket traffic.
- To switch versions, run `docker stop ocv-scrcpy-android android`, back up `/root/android/data` and check data compatibility before running `docker rm ocv-scrcpy-android android`. The installer reuses the data directory and preserves it on failure.
- To retire the endpoint, verify that `/etc/nginx/conf.d/oneclickvirt-android.conf`, `/etc/nginx/oneclickvirt-android.htpasswd` and `/root/android_info` belong to this installation before removal. Test with `nginx -t` and reload Nginx.

## Run the Docker-Android emulator {#docker-android}

[Docker-Android](https://github.com/budtmo/docker-android#quick-start) runs Android Emulator in a container and provides a noVNC desktop. This example uses Android 14. Check KVM on the x86_64 Ubuntu server first.

```shell
uname -m
ls -l /dev/kvm
```

The architecture should be `x86_64`, and Docker needs access to `/dev/kvm`. If the host is a VM, check that your provider enables nested virtualization. If KVM is unavailable, check the ReDroid requirements above.

### Start and connect

```shell
docker run -d --name android-web \
  --tmpfs /tmp:rw,nosuid,nodev,mode=1777,size=256m \
  -e EMULATOR_ADDITIONAL_ARGS="-no-snapshot" \
  --device /dev/kvm \
  -e EMULATOR_DEVICE="Samsung Galaxy S10" \
  -e WEB_VNC=true \
  -p 127.0.0.1:6080:6080 \
  -v android-web-data:/home/androidusr \
  budtmo/docker-android:emulator_14.0
```

For a local deployment, open `http://127.0.0.1:6080/`. For a remote deployment, keep the server port bound to loopback. Open a terminal on your own computer, replace `user@server` with your SSH username and server address, and keep this tunnel open.

```shell
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:6080:127.0.0.1:6080 user@server
```

Open `http://127.0.0.1:6080/` in your local browser and connect through noVNC. Once the Android home screen appears, click or drag to interact. Keep both noVNC and ADB off the public internet.

### Check boot status and keep your data

```shell
docker exec android-web cat device_status
docker exec android-web adb shell getprop sys.boot_completed
docker logs --tail 50 android-web
```

A `sys.boot_completed` value of `1` indicates a boot signal. The window service can still be unresponsive. If noVNC connects but the desktop stays blank, check KVM permissions and the container logs. Keep the default graphics settings shown above, as the upstream `EMULATOR_GPU=host` mode can run headless.

Stop the instance with `docker stop android-web` and start it again with `docker start android-web`. When recreating the container, keep the `android-web-data:/home/androidusr` mount to reuse your emulator data.

### The viewer is blank after restarting an existing container

Check `docker logs --tail 80 android-web` and `docker exec android-web tail -n 20 /home/androidusr/logs/display_screen.stderr.log` on the node. If you see `Server is already active for display 0`, identify the container and its volume first. A controller upgrade leaves existing container mounts unchanged.

For a standalone deployment, check `docker inspect android-web` for a named data volume under Mounts. Stop the container and back up the volume. Rename the old container for rollback and recreate it using the example above with the original image version, device, ports and volume name. Only one emulator may use the volume at a time. For a managed instance, have the administrator back up its volume and verify the recovery procedure first. Deleting or reinstalling the instance can remove the managed volume.
