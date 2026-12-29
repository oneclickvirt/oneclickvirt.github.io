---
outline: deep
description: Deploy iDroid with Docker on ARM64 Linux or an Apple silicon Mac and access iOS in a browser, locally or over an SSH tunnel.
---

# Use iOS in a browser with iDroid

[iDroid](https://github.com/tiann/iDroid#running-in-docker) uses `ikernel` to provide the kernel interfaces that iOS programs need to run on an ARM64 host. The Docker image includes a web viewer that displays the screen and sends your clicks and gestures to iOS. You can run the image directly without installing Android or an APK.

::: warning Experimental
iDroid is under development. Some apps and system services may not work. The image contains no Apple firmware. On first launch it downloads firmware from Apple, so check that your use complies with Apple's license terms before you start.
:::

## Check the Docker host

- **Linux servers** need a native ARM64 (`aarch64`) processor and Linux 5.13 or newer. See the [Docker installation guide](./docker_install) if needed. The `--platform linux/arm64` flag selects the image architecture. An ordinary x86_64 VPS still lacks the required CPU.
- **Apple silicon Macs** can run Docker through OrbStack, Docker Desktop, or Colima. Check the resources allocated to the Docker VM.
- **Resources** recommended by iDroid include at least 8 GB of RAM available to Docker and about 40 GB free on the disk that stores Docker volumes. Allow for a firmware download of about 11 GB on first launch.

Run this on the deployment host to check the architecture, kernel, and memory available to the Docker engine.

```shell
docker info | grep -E 'Architecture:|Kernel Version:|Total Memory:'
```

For a read-only check against OneClickVirt requirements, run the following on the Docker host with Python 3.8 or newer. It does not pull images, create containers or change host settings.

```shell
curl -fSL https://www.spiritlhl.net/scripts/check-mobile-viewer.py -o check-mobile-viewer.py
python3 check-mobile-viewer.py --preflight ios
```

For iDroid the script checks ARM64, Linux 5.13 or newer and at least 8 GiB of Docker memory. Confirm that the host is native ARM64 and allows `seccomp=unconfined` separately. It also checks for 40 GiB free in the default Docker volume directory. If the directory is inaccessible or inside a separate VM, check the storage there. Exit code 1 means that a requirement failed or could not be verified.

## Shared host preflight

Before starting iDroid, use the read-only preflight to collect the ARM64, Docker kernel, memory and disk requirements:

```shell
curl -fSL https://www.spiritlhl.net/scripts/ocv-host-preflight.py -o ocv-host-preflight.py
python3 ocv-host-preflight.py --profile ios
```

The script does not pull an image, create a container or change the host. It cannot replace an actual container launch with `seccomp=unconfined`, so follow this page when a `warn` result needs confirmation.

## Start iDroid

The upstream command requires `seccomp=unconfined`, which disables Docker's default system call filter for this container. Use an isolated test environment. Keep the viewer bound to the host's loopback address as shown below and off the public internet.

```shell
docker run --rm -it --name idroid-web \
  --platform linux/arm64 \
  --security-opt seccomp=unconfined \
  -p 127.0.0.1:8080:8080 \
  -v idroid-data:/data \
  ghcr.io/tiann/idroid:latest
```

Keep the terminal open during the initial firmware download and extraction. You can connect when `[web-panel] listening` appears, even if iOS is still booting. To keep iDroid running after you close your SSH session, replace `--rm -it` with `--rm -d` when launching the container and follow progress with `docker logs -f idroid-web`.

## Open the viewer

**For a local deployment**, open `http://127.0.0.1:8080/`.

**For a remote deployment**, open a separate terminal on your own computer. Replace `user@server` with your SSH username and server address and keep this tunnel open.

```shell
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:8080:127.0.0.1:8080 user@server
```

Open `http://127.0.0.1:8080/` in your local browser. If that port is busy on your computer, change only the first `8080` after `-L` to `18080` and open `http://127.0.0.1:18080/`.

Once the iOS Home Screen appears, click an icon or drag to swipe. Use **Home Swipe** to return to the Home Screen and **Wake / Power** to wake the display.

## Stop and start again

Press `Ctrl+C` in the foreground session or run this in another terminal on the Docker host.

```shell
docker stop idroid-web
```

The `--rm` option removes the container when it exits. The `idroid-data` volume retains the system and app data. Run the same launch command again to reuse the prepared system. Removing or changing the volume makes the original data unavailable to the new container.

## Troubleshoot a blank page or a stalled boot

Check the following in a second terminal on the Docker host.

```shell
docker logs --tail 50 idroid-web
curl -fsS http://127.0.0.1:8080/api/status
```

- **Connection refused** usually means the viewer has yet to start. Check the logs for firmware preparation progress. If the container exited and Docker removed it, run it in the foreground to see the error.
- **The status endpoint responds** once the viewer is up. A `connected` value of `true` with `frames` above `0` confirms it has received an image. If it is still waiting for the first frame, check the boot logs. Keep the internal port `27042` mentioned by the viewer private.
- **The viewer works on the server but fails locally.** Check that the SSH tunnel is still open and the browser uses the local forwarding port.

For more options, see the upstream [Dockerfile](https://github.com/tiann/iDroid/blob/main/Dockerfile) and [Compose example](https://github.com/tiann/iDroid/blob/main/docker-compose.yml). For Android, follow [Use Android in a browser](./docker_android).

## Check the local Docker viewer automatically

For the Docker command above, run the [check script](https://www.spiritlhl.net/scripts/check-mobile-viewer.py) on the Docker host with Python 3.8 or newer. It finds the actual local port and prints the SSH command. It leaves the container and port mappings unchanged. The script checks the Web Viewer connection and frame count. It does not request a screenshot.

```shell
curl -fSL https://www.spiritlhl.net/scripts/check-mobile-viewer.py -o check-mobile-viewer.py
python3 check-mobile-viewer.py idroid-web --wait 7200
```

Omit `--wait` for one check. Exit code 0 means the checks passed, 1 means the service is pending or unavailable, and 2 indicates an invalid configuration. The script requires a single viewer mapping on `127.0.0.1`.
