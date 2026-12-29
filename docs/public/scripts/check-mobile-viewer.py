#!/usr/bin/env python3
"""Check a local Docker-Android or iDroid deployment without changing its configuration."""
import argparse
import http.client
import json
import os
import re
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


def binding(name):
    # Request only the fields needed here. Avoid dumping environment variables.
    fields = "{{.Id}} {{.State.Status}} {{.Config.Image}} {{json .NetworkSettings.Ports}}"
    cid, state, image, raw = docker("container", "inspect", "-f", fields, name).split(" ", 3)
    if state != "running":
        raise Pending("Container state is " + state)
    repo = image.split("@", 1)[0].split(":", 1)[0]
    if repo.startswith("docker.io/"):
        repo = repo[len("docker.io/"):]
    ports = {"budtmo/docker-android": 6080, "ghcr.io/tiann/idroid": 8080}
    if repo not in ports:
        raise ValueError("Expected budtmo/docker-android or ghcr.io/tiann/idroid")
    guest = ports[repo]
    bindings = (json.loads(raw) or {}).get(str(guest) + "/tcp") or []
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
    else:
        adb = ("exec", "--user", "1300:1301", cid, "timeout", "-k", "1", "7", "adb", "shell")
        if docker(*adb, "getprop", "sys.boot_completed") != "1":
            raise Pending("Android is still booting")
        message = "Android boot completed and noVNC responded. Check the desktop in your browser"
    if binding(name) != (cid, guest, port):
        raise Pending("Container or binding changed during the check")
    return message, port


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("container", help="local container name or ID")
    parser.add_argument("--wait", type=int, default=0, metavar="SECONDS", help="retry for up to this many seconds")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", args.container) or not 0 <= args.wait <= 172800:
        parser.error("Specify a valid container name and a wait between 0 and 172800 seconds")
    try:
        require_local_engine()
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
