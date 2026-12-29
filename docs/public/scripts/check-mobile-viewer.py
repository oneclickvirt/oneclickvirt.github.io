#!/usr/bin/env python3
"""Check the local Docker host or a running Docker-Android, ReDroid or iDroid viewer."""
import argparse
import http.client
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import time


class Pending(Exception):
    """The viewer or the guest is still starting."""


def docker(*args):
    try:
        result = subprocess.run(["docker", *args], stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL, timeout=10, check=True)
    except FileNotFoundError:
        raise ValueError("Docker CLI not found") from None
    except subprocess.TimeoutExpired:
        raise Pending("Docker command timed out") from None
    except subprocess.CalledProcessError:
        raise Pending("Check the container name, Docker permissions and guest state") from None
    return result.stdout.decode("utf-8", errors="replace").strip()


def require_local_engine():
    endpoint = os.environ.get("DOCKER_HOST")
    if not endpoint or os.environ.get("DOCKER_CONTEXT"):
        endpoint = docker("context", "inspect", "-f", "{{.Endpoints.docker.Host}}")
    if not endpoint.startswith(("unix://", "npipe://")):
        raise ValueError("Run this check on the Docker host using its local Docker context")


def kvm_version():
    # KVM_GET_API_VERSION does not create a virtual machine.
    import fcntl
    fd = os.open("/dev/kvm", os.O_RDWR | os.O_NOFOLLOW)
    try:
        return fcntl.ioctl(fd, 0xAE00)
    finally:
        os.close(fd)


def preflight(target):
    """Check OneClickVirt sizing without pulling or running any image."""
    fields = ("{{.OSType}} {{.Architecture}} {{.KernelVersion}} "
              "{{.NCPU}} {{.MemTotal}} {{.DockerRootDir}}")
    system, arch, kernel, cores, memory, root = docker("info", "--format", fields).split(" ", 5)
    android = target == "android"
    min_ram, min_disk = (12, 16) if android else (8, 40)
    gib = 1 << 30
    print(f"Docker engine {system}/{arch}, kernel {kernel}, {cores} CPUs, {int(memory)/gib:.2f} GiB RAM")
    problems = []
    if system != "linux":
        problems.append("Use a Linux Docker engine")
    if int(memory) < min_ram * gib:
        problems.append(f"OneClickVirt requires at least {min_ram} GiB of Docker memory")
    # The CLI can be on macOS or Windows with the daemon in a Linux VM.
    # Never measure free space or KVM on the wrong side of that boundary.
    local_linux = (platform.system() == "Linux" and platform.release() == kernel
                   and platform.machine() == arch)
    if android:
        if arch not in ("x86_64", "amd64"):
            problems.append("Docker-Android needs an x86_64 engine")
        if int(cores) < 8:
            problems.append("OneClickVirt requires at least 8 CPUs for the emulator")
        if not local_linux:
            problems.append("Run on the Linux engine host to check /dev/kvm")
        else:
            try:
                if kvm_version() != 12:
                    problems.append("Unexpected KVM API version")
            except OSError:
                problems.append("Cannot open and query /dev/kvm read-write. Check permissions and nested virtualization")
        print("The container will also need access to /dev/kvm")
    else:
        if arch not in ("aarch64", "arm64"):
            problems.append("iDroid needs a native ARM64 engine")
        version = re.match(r"^(\d+)\.(\d+)(?:[.\-+]|$)", kernel)
        if not version or tuple(map(int, version.groups())) < (5, 13):
            problems.append("iDroid needs Linux 5.13 or newer")
        print("Confirm native ARM64 and permission to use seccomp=unconfined before starting iDroid")
    free = None
    if local_linux and os.path.isabs(root):
        try:
            free = shutil.disk_usage(os.path.join(root, "volumes")).free
        except OSError:
            pass
    if free is None:
        problems.append(f"Cannot verify Docker volume space here. Check for at least {min_disk} GiB on the engine")
    else:
        print(f"Default Docker volume storage has {free/gib:.2f} GiB free")
        if free < min_disk * gib:
            problems.append(f"Free at least {min_disk} GiB for the data volume")
    for problem in problems:
        print(problem, file=sys.stderr)
    if not problems:
        print("Static host checks passed. Check the running viewer separately after deployment.")
    return int(bool(problems))


def binding(name):
    # Request only the fields needed here. Avoid dumping environment variables.
    fields = "{{.Id}} {{.State.Status}} {{.Config.Image}} {{json .NetworkSettings.Ports}}"
    cid, state, image, raw = docker("container", "inspect", "-f", fields, name).split(" ", 3)
    if state != "running":
        raise Pending("Container state is " + state)
    repo = image.split("@", 1)[0].split(":", 1)[0]
    if repo.startswith("docker.io/"):
        repo = repo[len("docker.io/"):]
    ports = {"budtmo/docker-android": 6080, "ghcr.io/tiann/idroid": 8080, "redroid/redroid": 8000}
    if repo not in ports:
        raise ValueError("Expected budtmo/docker-android, redroid/redroid or ghcr.io/tiann/idroid")
    guest = ports[repo]
    mappings = json.loads(raw) or {}
    if not isinstance(mappings, dict):
        raise ValueError("Unexpected Docker port configuration")
    if any(item.get("HostIp") != "127.0.0.1" for item in mappings.get("5555/tcp") or []):
        raise ValueError("ADB port 5555 must not be public")
    bindings = mappings.get(str(guest) + "/tcp") or []
    if len(bindings) != 1 or bindings[0].get("HostIp") != "127.0.0.1":
        raise ValueError(f"Expected one loopback mapping for {guest}/tcp. Check docker port and avoid public access.")
    port = int(bindings[0]["HostPort"])
    if not 1 <= port <= 65535:
        raise ValueError("Unexpected host port")
    return cid, guest, port


def get(port, path):
    # Do not inherit HTTP proxy settings, follow redirects or request a screenshot.
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=4)
    try:
        conn.request("GET", path)
        reply = conn.getresponse()
        if reply.status != 200:
            raise Pending(f"{path} returned HTTP {reply.status}")
        return reply.read(16384)
    except (OSError, http.client.HTTPException):
        raise Pending("Viewer did not respond on the local Docker port") from None
    finally:
        conn.close()


def has_app_window(windows):
    # sys.boot_completed can remain set across a framework crash. Reject
    # setup placeholders and ANRs without printing app names or window titles.
    focus = re.findall(r"(?im)^\s*mCurrentFocus=(.+)$", windows)
    if len(focus) != 1 or not focus[0].lower().startswith("window{"):
        return False
    window = focus[0].lower().strip()
    if re.fullmatch(r"window\{\S+ u0 immersivemodeconfirmation\}", window):
        app = re.search(r"(?im)^\s*mFocusedApp=ActivityRecord\{\S+ u0 (\S+)", windows)
        window = app[1].lower() if app else ""
    return "/" in window and not any(word in window for word in
                                     ("fallbackhome", "not responding", "application error"))


def check(name):
    cid, guest, port = binding(name)
    if not get(port, "/"):
        raise Pending("Viewer returned an empty page")
    if guest == 8080:
        try:
            status = json.loads(get(port, "/api/status"))
        except ValueError:
            raise Pending("Invalid iDroid status response") from None
        if not isinstance(status, dict) or status.get("connected") is not True or status.get("power") is False:
            raise Pending("iDroid display is offline")
        frames = status.get("frames")
        if type(frames) is not int or frames <= 0:
            raise Pending("Waiting for the first iDroid frame")
        message = "iDroid viewer has received frames"
    elif guest == 8000:
        if docker("exec", cid, "getprop", "sys.boot_completed") != "1":
            raise Pending("ReDroid is still booting")
        message = "ReDroid boot completed and the local viewer responded. Check the Nginx sign-in page separately"
    else:
        adb = ("exec", "--user", "1300:1301", cid, "timeout", "-k", "1", "7", "adb", "shell")
        if docker(*adb, "getprop", "sys.boot_completed") != "1":
            raise Pending("Android is still booting")
        windows = docker(*adb, 'dumpsys window displays | grep -E "mCurrentFocus=|mFocusedApp=" | head -2')
        if "mCurrentFocus=" not in windows:
            windows = docker(*adb, 'dumpsys window | grep -E "mCurrentFocus=|mFocusedApp=" | head -2')
        if not has_app_window(windows):
            raise Pending("Android has no usable foreground app yet")
        message = "Android has a foreground app and noVNC responded. Check interaction in your browser"
    if binding(name) != (cid, guest, port):
        raise Pending("Container or binding changed during the check")
    return message, port


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("container", nargs="?", help="local container name or ID")
    parser.add_argument("--preflight", choices=("android", "ios"), help="check the host before deployment")
    parser.add_argument("--wait", type=int, default=0, metavar="SECONDS", help="retry for up to this many seconds")
    args = parser.parse_args()
    if args.preflight and (args.container or args.wait):
        parser.error("--preflight does not take a container or a wait time")
    if not args.preflight and (not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", args.container or "")
                               or not 0 <= args.wait <= 172800):
        parser.error("Specify a valid container name and a wait between 0 and 172800 seconds")
    try:
        require_local_engine()
        if args.preflight:
            return preflight(args.preflight)
    except (ValueError, Pending) as exc:
        print(exc, file=sys.stderr)
        return 2
    deadline = time.monotonic() + args.wait
    last = None
    while True:
        if last is not None and time.monotonic() >= deadline:
            return 1
        try:
            message, port = check(args.container)
        except Pending as exc:
            if str(exc) != last:
                last = str(exc)
                print(last, file=sys.stderr, flush=True)
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return 1
            time.sleep(min(5, remaining))
            continue
        except (KeyError, TypeError, ValueError) as exc:
            print(f"Cannot verify local Docker viewer. {exc}", file=sys.stderr)
            return 2
        print(message)
        print(f"http://127.0.0.1:{port}/")
        print("For remote access run this on your own computer, replacing user@server")
        print(f"ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:{port}:127.0.0.1:{port} user@server")
        return 0


if __name__ == "__main__":
    sys.exit(main())
