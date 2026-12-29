---
outline: deep
description: Choose ReDroid with ws-scrcpy or Docker-Android with noVNC based on your server's architecture, Binder support, and KVM access.
---

# Use Android in a browser {#running-android-virtual-machine-in-docker}

Android runs on a server with [Docker](./docker_install) installed. Your browser displays the screen and sends mouse, keyboard, and touch input. Choose one setup based on the host.

| Host | Deployment | Browser access |
| --- | --- | --- |
| x86_64 or ARM64 Linux with Android Binder support, no KVM required | [ReDroid container + ws-scrcpy](#one-click-deployment) | Nginx sign-in page on port `80` by default |
| x86_64 Ubuntu with access to `/dev/kvm` | [Docker-Android emulator + noVNC](#docker-android) | Local port `6080` |

For iOS, see the [iDroid deployment guide](./docker_ios).

## Shared host preflight

Before the mobile viewer check, collect the host requirements with the shared read-only preflight. It does not pull an image, create a container or change the host:

```shell
curl -fSL https://www.spiritlhl.net/scripts/ocv-host-preflight.py -o ocv-host-preflight.py
python3 ocv-host-preflight.py --profile android-redroid
```

After preflight, use `check-mobile-viewer.py` from this page to verify the deployed web endpoint and guest desktop. See [interactive and unattended node setup](../oneclickvirt/environment_modes) for exit codes and `warn` results.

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
2. The viewer runs in Docker without a host Node.js installation or reboot. The default boot check waits up to 180 seconds for two consecutive Android and viewer checks. Nginx must then reject anonymous requests and accept valid credentials. On a slow host run `ANDROID_BOOT_TIMEOUT_SECONDS=600 bash create_android.sh`.
3. To use a domain, point its A record to the server's IPv4 address before answering `yes` at the domain prompt. Leave the prompt blank to use the IP address. Open `http://SERVER_IPV4/` or `http://YOUR_DOMAIN/`, sign in with the credentials from the next step, and select **H264 Converter** in the device list.
4. To retrieve the credentials, run `cat /root/android_info` on the server. Keep this file private as it contains the password in plain text.

### Install an APK file {#install-the-apk-file}

Click **list files** in the device list, open `/storage/emulated/0/Download`, drag in the APK, and wait for the upload to finish. Return to Android, open the Downloads folder in the file manager, and tap the APK to confirm installation.

### Restart, troubleshoot, or remove ReDroid

Both containers use `unless-stopped`. Stop the viewer first and start Android first. Run these checks on the Docker host with Python 3.8 or newer.

```shell
docker port android
docker logs --tail 50 android
docker logs --tail 50 ocv-scrcpy-android
docker exec ocv-scrcpy-android adb devices
nginx -t
curl -fSL https://www.spiritlhl.net/scripts/check-mobile-viewer.py -o check-mobile-viewer.py
python3 check-mobile-viewer.py android --wait 180
```

- The script checks Android boot completion and the local viewer. Correct any public ADB mappings first. For `401` check credentials, and for `502` check viewer logs. A custom reverse proxy must forward WebSocket traffic.
- To switch versions, run `docker stop ocv-scrcpy-android android`, back up `/root/android/data` and check data compatibility before running `docker rm ocv-scrcpy-android android`. The installer reuses the data directory and preserves it on failure.
- To retire the endpoint, verify that `/etc/nginx/conf.d/oneclickvirt-android.conf`, `/etc/nginx/oneclickvirt-android.htpasswd` and `/root/android_info` belong to this installation before removal. Test with `nginx -t` and reload Nginx.

## Docker-Android host preflight

Docker-Android requires x86_64, at least 8 visible CPUs, 12 GiB of Docker memory, `/dev/kvm` and 16 GiB of Docker storage. Run the read-only preflight first:

```shell
python3 ocv-host-preflight.py --profile android-emulator
```

If you have not downloaded the script yet, use the download command above.

## Run the Docker-Android emulator {#docker-android}

[Docker-Android](https://github.com/budtmo/docker-android#quick-start) runs Android Emulator in a container and provides a noVNC desktop. This example uses Android 14. Check KVM on the x86_64 Ubuntu server first.

```shell
uname -m
ls -l /dev/kvm
```

The architecture should be `x86_64`, and Docker needs access to `/dev/kvm`. If the host is a VM, check that your provider enables nested virtualization. If KVM is unavailable, check the ReDroid requirements above.

For a read-only check against OneClickVirt requirements, run the following on the Docker host with Python 3.8 or newer. It does not pull images, create containers or change host settings.

```shell
curl -fSL https://www.spiritlhl.net/scripts/check-mobile-viewer.py -o check-mobile-viewer.py
python3 check-mobile-viewer.py --preflight android
```

For Docker-Android the script checks x86_64, 8 CPUs, 12 GiB of Docker memory and the KVM API. It checks access as the current user. Confirm device access inside the container separately. It also checks for 16 GiB free in the default Docker volume directory. If the directory is inaccessible or inside a separate VM, check the storage there. Exit code 1 means that a requirement failed or could not be verified.

### Start and connect

```shell
docker run -d --name android-web \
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

A `sys.boot_completed` value of `1` confirms Android has finished booting. If noVNC connects but the desktop stays blank, check KVM permissions and the container logs. Keep the default graphics settings shown above, as the upstream `EMULATOR_GPU=host` mode can run headless.

Stop the instance with `docker stop android-web` and start it again with `docker start android-web`. When recreating the container, keep the `android-web-data:/home/androidusr` mount to reuse your emulator data.

## Check the local Docker viewer automatically

For the Docker command above, run the [check script](https://www.spiritlhl.net/scripts/check-mobile-viewer.py) on the Docker host with Python 3.8 or newer. It finds the actual local port and prints the SSH command. It leaves the container and port mappings unchanged. The script checks noVNC, Android boot completion and the foreground window. It keeps waiting during startup, when the window service is unavailable or while an app is unresponsive. Confirm interaction in your browser.

```shell
curl -fSL https://www.spiritlhl.net/scripts/check-mobile-viewer.py -o check-mobile-viewer.py
python3 check-mobile-viewer.py android-web --wait 1800
```

Omit `--wait` for one check. Exit code 0 means the checks passed, 1 means the service is pending or unavailable, and 2 indicates an invalid configuration. The script requires a single viewer mapping on `127.0.0.1`.
