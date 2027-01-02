---
outline: deep
description: Deploy iDroid with Docker on ARM64 Linux or an Apple silicon Mac and access iOS in a browser, locally or over an SSH tunnel.
---

# Use iOS in a browser with iDroid

[iDroid](https://github.com/tiann/iDroid#running-in-docker) uses `ikernel` to provide the kernel interfaces that iOS programs need to run on an ARM64 host. The Docker image includes a web viewer that displays the screen and sends your clicks and gestures to iOS. You can run the image directly without installing Android or an APK.

::: warning Firmware and first boot
iDroid is under development. Some apps and system services may not work. The image contains no Apple firmware. On first launch it downloads firmware from Apple, so check that your use complies with Apple's license terms before you start.
:::

::: tip Using OneClickVirt
New iDroid images are inactive by default. Ask an administrator to search for `idroid` in **System Images** and select **Activate** for the ARM64 version matching your Docker or OrbStack node. Each provider keeps its own selection across catalog syncs.

Select an iDroid image. The controller checks native ARM64, Linux 5.13 or newer, memory and container permissions. It checks the actual volume for 40 GiB free before firmware download. The controller checks the viewer twice. It keeps waiting on a blank frame or a centered boot logo on black. A still Home Screen can pass. Once ready, open **Web Console**, tap Settings and select **Home Swipe** to confirm that touch works. After first boot the controller requests automatic recovery on Docker restart. Explicitly stopped instances stay stopped. The commands below are for standalone deployments.

To pin a version, select `idroid-v0.15.2`, `idroid-v0.15.1` or `idroid-v0.15.0`. Updated controllers include these and earlier versions in the built-in catalog, so you can import them even when the remote catalog is unavailable. The first deployment still needs access to the registry and Apple’s firmware servers.
:::

::: details How do I test taps and swipes in iDroid?
Drag across the Home Screen, open an app, then use **Home Swipe** below the viewer to return. Use **Wake / Power** if the display has gone to sleep after startup. Allow the first firmware download and initialization to finish without recreating the instance.

![iDroid Home Screen with Home Swipe and Wake / Power below it](../../../guide/docker/images/idroid-home.webp)
:::

## Check the Docker host

- **Linux servers** need a native ARM64 (`aarch64`) processor and Linux 5.13 or newer. See the [Docker installation guide](./docker_install) if needed. The `--platform linux/arm64` flag selects the image architecture. An ordinary x86_64 VPS still lacks the required CPU.
- **Apple silicon Macs** can run Docker through OrbStack, Docker Desktop, or Colima. Check the resources allocated to the Docker VM.
- **Resources** recommended by iDroid include at least 8 GB of RAM available to Docker and about 40 GB free on the disk that stores Docker volumes. Allow for a firmware download of about 11 GB on first launch.

Run this on the deployment host to check the architecture, kernel, and memory available to the Docker engine.

```shell
docker info | grep -E 'Architecture:|Kernel Version:|Total Memory:'
```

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
