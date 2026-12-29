#!/usr/bin/env python3
"""Read-only host capability checks for the OneClickVirt guides.

The script deliberately does not install packages, load kernel modules, pull
images, create containers, change networking, or write files.  It reports the
facts that determine whether a documented runtime or guest profile can be
attempted on the current host.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Iterable

GiB = 1024 ** 3


@dataclass
class Check:
    name: str
    status: str  # pass, warn, fail, skip
    value: str
    detail: str


class Preflight:
    def __init__(self, profile: str, json_output: bool = False) -> None:
        self.profile = profile
        self.json_output = json_output
        self.checks: list[Check] = []
        self._command_cache: dict[tuple[str, ...], tuple[int, str, str]] = {}

    def add(self, name: str, status: str, value: Any = "", detail: str = "") -> None:
        self.checks.append(Check(name, status, str(value), detail))

    def command(self, *args: str, timeout: float = 5) -> tuple[int, str, str]:
        key = tuple(args)
        if key in self._command_cache:
            return self._command_cache[key]
        try:
            result = subprocess.run(
                list(args),
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                timeout=timeout,
                check=False,
            )
            value = (result.returncode, result.stdout.strip(), result.stderr.strip())
        except (FileNotFoundError, PermissionError) as exc:
            value = (127, "", str(exc))
        except subprocess.TimeoutExpired:
            value = (124, "", "timed out")
        self._command_cache[key] = value
        return value

    def executable(self, name: str, required: bool = False) -> None:
        path = shutil.which(name)
        if path:
            self.add(f"command:{name}", "pass", path, "executable is available")
        elif required:
            self.add(f"command:{name}", "fail", "missing", "required executable is not available")
        else:
            self.add(f"command:{name}", "warn", "missing", "optional executable is not available")

    def linux_host(self) -> None:
        system = platform.system().lower()
        self.add("host:os", "pass" if system == "linux" else "warn", system, "Linux is required for kernel-backed profiles")
        machine = platform.machine().lower()
        normalized = {
            "x86_64": "amd64", "amd64": "amd64", "aarch64": "arm64", "arm64": "arm64",
            "armv8l": "arm64", "riscv64": "riscv64",
        }.get(machine, machine or "unknown")
        self.add("host:architecture", "pass", normalized, f"platform.machine()={machine or 'unknown'}")
        release = platform.release()
        kernel = self.kernel_tuple(release)
        self.add("host:kernel", "pass" if kernel else "warn", release or "unknown", "kernel version is readable" if kernel else "kernel version could not be parsed")
        self.add("host:cpu", "pass" if (os.cpu_count() or 0) >= 1 else "fail", os.cpu_count() or 0, "logical CPU count")
        memory = self.memory_bytes()
        self.add("host:memory", "pass" if memory else "warn", self.human_bytes(memory) if memory else "unknown", "host memory from /proc/meminfo" if memory else "memory could not be read")
        self.add("host:ipv4", "pass" if self.has_ip_command() else "warn", "available" if self.has_ip_command() else "unknown", "the script does not alter network configuration")
        self.check_disk("/", 3 * GiB, "host:root-disk")

    @staticmethod
    def kernel_tuple(value: str) -> tuple[int, ...] | None:
        match = re.match(r"^(\d+)(?:\.(\d+))?(?:\.(\d+))?", value or "")
        if not match:
            return None
        return tuple(int(part or 0) for part in match.groups())

    @staticmethod
    def memory_bytes() -> int:
        try:
            for line in Path("/proc/meminfo").read_text(encoding="utf-8").splitlines():
                if line.startswith("MemTotal:"):
                    return int(line.split()[1]) * 1024
        except (OSError, ValueError):
            return 0
        return 0

    @staticmethod
    def human_bytes(value: int) -> str:
        if value <= 0:
            return "0 B"
        units = ("B", "KiB", "MiB", "GiB", "TiB")
        index = min(len(units) - 1, int((value.bit_length() - 1) / 10))
        return f"{value / (1024 ** index):.1f} {units[index]}"

    @staticmethod
    def has_ip_command() -> bool:
        return bool(shutil.which("ip"))

    def check_disk(self, path: str, minimum: int, name: str) -> int:
        try:
            available = shutil.disk_usage(path).free
        except OSError as exc:
            self.add(name, "warn", "unknown", f"cannot inspect {path}: {exc}")
            return 0
        self.add(name, "pass" if available >= minimum else "fail", self.human_bytes(available), f"free space at {path}, required >= {self.human_bytes(minimum)}")
        return available

    def docker_info(self) -> dict[str, Any]:
        code, out, err = self.command("docker", "info", "--format", "{{json .}}", timeout=8)
        if code != 0:
            self.add("docker:daemon", "fail", "unavailable", err or "docker info failed")
            return {}
        try:
            info = json.loads(out)
        except json.JSONDecodeError:
            self.add("docker:daemon", "warn", "unreadable", "docker info returned non-JSON output")
            return {}
        self.add("docker:daemon", "pass", "running", "Docker info is available")
        result: dict[str, Any] = {}
        for key in ("Architecture", "KernelVersion", "MemTotal", "NCPU", "DockerRootDir", "SecurityOptions", "ServerVersion"):
            if key in info:
                result[key] = info[key]
        if info.get("Architecture"):
            self.add("docker:architecture", "pass", info["Architecture"], "Docker server architecture")
        if info.get("KernelVersion"):
            self.add("docker:kernel", "pass", info["KernelVersion"], "Docker server kernel")
        if info.get("MemTotal"):
            memory = int(info["MemTotal"])
            self.add("docker:memory", "pass" if memory >= 2 * GiB else "fail", self.human_bytes(memory), "Docker engine memory")
        root = info.get("DockerRootDir")
        if root:
            result["DockerRootDir"] = root
            self.check_disk(root, 3 * GiB, "docker:disk")
        options = info.get("SecurityOptions") or []
        if any("seccomp" in str(option).lower() for option in options):
            self.add("docker:seccomp", "warn", "runtime-dependent", "seccomp=unconfined must be tested for the individual iDroid container; this read-only check does not launch it")
        else:
            self.add("docker:seccomp", "warn", "unknown", "Docker did not expose a seccomp capability")
        return result

    def kvm(self, required: bool = False) -> None:
        path = Path("/dev/kvm")
        if not path.exists():
            self.add("kvm:device", "fail" if required else "warn", "missing", "/dev/kvm is not present")
            return
        readable = os.access(path, os.R_OK)
        writable = os.access(path, os.W_OK)
        status = "pass" if readable and writable else ("fail" if required else "warn")
        self.add("kvm:device", status, f"read={readable},write={writable}", "KVM device access for the current user")

    def binder(self, required: bool = False) -> None:
        candidates = [Path("/dev/binder"), Path("/dev/binderfs"), Path("/sys/module/binder_linux")]
        found = next((str(path) for path in candidates if path.exists()), "")
        self.add("android:binder", "pass" if found else ("fail" if required else "warn"), found or "missing", "binder support detected" if found else "binderfs or binder_linux is not visible")
        ashmem = Path("/dev/ashmem").exists() or Path("/sys/module/ashmem_linux").exists()
        self.add("android:ashmem", "pass" if ashmem else "warn", "present" if ashmem else "missing", "ReDroid 16 may require ashmem compatibility")

    def profile_android(self, ios: bool = False) -> None:
        self.linux_host()
        if ios:
            machine = platform.machine().lower()
            native_arm = machine in {"aarch64", "arm64", "armv8l"}
            self.add("ios:native-arm64", "pass" if native_arm else "fail", machine or "unknown", "iDroid requires a native ARM64 host")
            self.executable("docker", required=True)
            docker = self.docker_info()
            docker_kernel = str(docker.get("KernelVersion") or "")
            kernel_value = docker_kernel or platform.release()
            kernel = self.kernel_tuple(kernel_value)
            supported_kernel = bool(kernel and kernel >= (5, 13, 0))
            self.add("ios:kernel", "pass" if supported_kernel else "fail", kernel_value or "unknown", "Docker's Linux kernel must be >= 5.13")
            docker_memory = docker.get("MemTotal")
            try:
                memory = int(docker_memory) if docker_memory is not None else self.memory_bytes()
            except (TypeError, ValueError):
                memory = self.memory_bytes()
            self.add("ios:memory", "pass" if memory >= 8 * GiB else "fail", self.human_bytes(memory) if memory else "unknown", "at least 8 GiB must be visible to Docker")
            docker_root = str(docker.get("DockerRootDir") or "/var/lib/docker")
            self.check_disk(docker_root, 40 * GiB, "ios:docker-disk")
            self.add("ios:seccomp", "warn", "manual", "the container must be launched with seccomp=unconfined; a safe host-only check cannot prove this")
            return
        self.binder(required=True)
        self.check_disk("/var/lib/docker", 15 * GiB, "android:redroid-disk")
        self.executable("docker", required=True)
        self.docker_info()

    def profile_android_emulator(self) -> None:
        self.linux_host()
        self.executable("docker", required=True)
        docker = self.docker_info()
        machine = str(docker.get("Architecture") or platform.machine()).lower()
        x86 = machine in {"amd64", "x86_64"}
        self.add("android-emulator:architecture", "pass" if x86 else "fail", machine or "unknown", "Docker-Android requires an x86_64 Docker engine")
        try:
            cpus = int(docker.get("NCPU")) if docker.get("NCPU") is not None else (os.cpu_count() or 0)
        except (TypeError, ValueError):
            cpus = os.cpu_count() or 0
        self.add("android-emulator:cpu", "pass" if cpus >= 8 else "fail", cpus, "Docker-Android requires at least 8 visible CPUs")
        try:
            memory = int(docker.get("MemTotal")) if docker.get("MemTotal") is not None else self.memory_bytes()
        except (TypeError, ValueError):
            memory = self.memory_bytes()
        self.add("android-emulator:memory", "pass" if memory >= 12 * GiB else "fail", self.human_bytes(memory) if memory else "unknown", "Docker-Android requires at least 12 GiB visible to Docker")
        self.kvm(required=True)
        self.check_disk(str(docker.get("DockerRootDir") or "/var/lib/docker"), 16 * GiB, "android-emulator:docker-disk")

    def profile_runtime(self, runtime: str) -> None:
        self.linux_host()
        required = runtime in {"docker", "podman", "containerd", "incus", "lxd"}
        command = runtime
        if runtime == "containerd":
            command = "containerd"
        self.executable(command, required=required)
        if runtime == "docker":
            self.docker_info()
        elif runtime == "podman":
            code, out, err = self.command("podman", "info", "--format", "json", timeout=8)
            self.add("podman:daemon", "pass" if code == 0 else "warn", "running" if code == 0 else "unavailable", out[:160] if code == 0 else (err or "podman info failed"))
        elif runtime == "containerd":
            self.executable("nerdctl", required=False)
            self.executable("runc", required=False)
        elif runtime in {"incus", "lxd"}:
            code, out, err = self.command(runtime, "info", timeout=8)
            self.add(f"{runtime}:daemon", "pass" if code == 0 else "warn", "running" if code == 0 else "unavailable", out[:160] if code == 0 else (err or f"{runtime} info failed"))

    def profile_pve(self) -> None:
        self.linux_host()
        self.executable("qm", required=True)
        self.executable("pvesh", required=False)
        self.add("pve:configuration", "pass" if Path("/etc/pve").exists() else "warn", "/etc/pve" if Path("/etc/pve").exists() else "missing", "Proxmox configuration directory")
        self.kvm(required=False)
        self.check_disk("/var/lib/vz", 20 * GiB, "pve:storage")

    def profile_qemu(self) -> None:
        self.linux_host()
        self.executable("virsh", required=True)
        qemu = next((name for name in ("qemu-system-x86_64", "qemu-system-aarch64") if shutil.which(name)), None)
        if qemu:
            self.executable(qemu, required=True)
        else:
            self.add("qemu:binary", "fail", "missing", "qemu-system binary is not available")
        self.kvm(required=False)

    def profile_kubevirt(self) -> None:
        self.linux_host()
        self.executable("kubectl", required=True)
        self.executable("k3s", required=False)
        self.kvm(required=False)
        self.check_disk("/var/lib/rancher", 20 * GiB, "kubevirt:disk")

    def run(self) -> int:
        if self.profile in {"android", "android-redroid"}:
            self.profile_android(False)
        elif self.profile == "android-emulator":
            self.profile_android_emulator()
        elif self.profile == "ios":
            self.profile_android(True)
        elif self.profile in {"docker", "podman", "containerd", "incus", "lxd"}:
            self.profile_runtime(self.profile)
        elif self.profile == "pve":
            self.profile_pve()
        elif self.profile == "qemu":
            self.profile_qemu()
        elif self.profile == "kubevirt":
            self.profile_kubevirt()
        else:
            raise ValueError(f"unknown profile: {self.profile}")
        return self.render()

    def render(self) -> int:
        failures = sum(check.status == "fail" for check in self.checks)
        warnings = sum(check.status == "warn" for check in self.checks)
        if self.json_output:
            print(json.dumps({"profile": self.profile, "checks": [asdict(check) for check in self.checks], "failures": failures, "warnings": warnings}, ensure_ascii=False, indent=2))
        else:
            print(f"OneClickVirt host preflight: {self.profile}")
            for check in self.checks:
                print(f"[{check.status.upper():5}] {check.name}: {check.value} — {check.detail}")
            print(f"Summary: {failures} failure(s), {warnings} warning(s)")
        return 1 if failures else 0


def parse_args(argv: Iterable[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Read-only host capability checks for OneClickVirt guide workflows")
    parser.add_argument("--profile", required=True, choices=("android", "android-redroid", "android-emulator", "ios", "docker", "podman", "containerd", "incus", "lxd", "pve", "qemu", "kubevirt"), help="runtime or guest profile to check")
    parser.add_argument("--json", action="store_true", dest="json_output", help="emit machine-readable JSON")
    return parser.parse_args(list(argv))


def main(argv: Iterable[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    try:
        return Preflight(args.profile, args.json_output).run()
    except KeyboardInterrupt:
        print("interrupted", file=sys.stderr)
        return 130
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
