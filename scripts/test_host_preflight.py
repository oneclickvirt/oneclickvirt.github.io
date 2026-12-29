#!/usr/bin/env python3
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import unittest
from unittest import mock

_script = Path(__file__).with_name("ocv-host-preflight.py")
_spec = importlib.util.spec_from_file_location("ocv_host_preflight", _script)
_module = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = _module
_spec.loader.exec_module(_module)
GiB, Preflight = _module.GiB, _module.Preflight


class HostPreflightTests(unittest.TestCase):
    def test_public_download_matches_source(self):
        root = __import__("pathlib").Path(__file__).resolve().parents[1]
        self.assertEqual((root / "scripts/ocv-host-preflight.py").read_bytes(), (root / "docs/public/scripts/ocv-host-preflight.py").read_bytes())

    def test_android_requires_binder_and_docker(self):
        check = Preflight("android")
        with mock.patch.object(check, "linux_host"), mock.patch.object(check, "binder") as binder, mock.patch.object(check, "check_disk") as disk, mock.patch.object(check, "executable") as executable, mock.patch.object(check, "docker_info", return_value={}):
            check.profile_android(False)
        binder.assert_called_once_with(required=True)
        executable.assert_called_once_with("docker", required=True)
        disk.assert_called_once_with("/var/lib/docker", 15 * GiB, "android:redroid-disk")

    def test_android_emulator_enforces_kvm_and_resources(self):
        check = Preflight("android-emulator")
        with mock.patch.object(check, "linux_host"), mock.patch.object(check, "executable"), mock.patch.object(check, "docker_info", return_value={"Architecture": "amd64", "NCPU": 8, "MemTotal": 12 * GiB, "DockerRootDir": "/engine/root"}), mock.patch.object(check, "kvm") as kvm, mock.patch.object(check, "check_disk") as disk:
            check.profile_android_emulator()
        values = {item.name: item for item in check.checks}
        self.assertEqual(values["android-emulator:architecture"].status, "pass")
        self.assertEqual(values["android-emulator:cpu"].status, "pass")
        self.assertEqual(values["android-emulator:memory"].status, "pass")
        kvm.assert_called_once_with(required=True)
        disk.assert_called_once_with("/engine/root", 16 * GiB, "android-emulator:docker-disk")

    def test_ios_uses_docker_kernel_memory_and_root(self):
        check = Preflight("ios")
        with mock.patch.object(check, "linux_host"), mock.patch.object(check, "executable"), mock.patch.object(check, "docker_info", return_value={"KernelVersion": "6.8.0", "MemTotal": 16 * GiB, "DockerRootDir": "/engine/root"}), mock.patch.object(check, "check_disk") as disk:
            with mock.patch("platform.machine", return_value="arm64"):
                with mock.patch("platform.release", return_value="25.0.0"):
                    check.profile_android(True)
        values = {item.name: item for item in check.checks}
        self.assertEqual(values["ios:kernel"].status, "pass")
        self.assertEqual(values["ios:memory"].status, "pass")
        disk.assert_called_once_with("/engine/root", 40 * GiB, "ios:docker-disk")
        self.assertEqual(values["ios:seccomp"].status, "warn")

    def test_render_json_returns_failure_exit_code(self):
        check = Preflight("test", json_output=True)
        check.add("example", "fail", "bad", "reason")
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = check.render()
        self.assertEqual(result, 1)
        payload = json.loads(output.getvalue())
        self.assertEqual(payload["failures"], 1)
        self.assertEqual(payload["checks"][0]["name"], "example")

    def test_kernel_tuple(self):
        self.assertEqual(Preflight.kernel_tuple("6.8.0-31-generic"), (6, 8, 0))
        self.assertIsNone(Preflight.kernel_tuple("unknown"))


if __name__ == "__main__":
    unittest.main()
