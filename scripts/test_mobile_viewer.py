import importlib.util
import json
import os
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

script = Path(__file__).resolve().parents[1] / "docs/public/scripts/check-mobile-viewer.py"
spec = importlib.util.spec_from_file_location("viewer", script)
viewer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(viewer)


def container(host="127.0.0.1", port=18080, state="running", android=False):
    ref, guest = ("budtmo/docker-android:emulator_14.0", "6080") if android else ("ghcr.io/tiann/idroid:latest", "8080")
    return f"cid {state} {ref} " + json.dumps({guest + "/tcp": [{"HostIp": host, "HostPort": str(port)}]})


class TestViewer(unittest.TestCase):
    def host(self, target="android", arch="x86_64", kernel="6.8.0-cloud", cpus=8,
             ram=12, space=40, api=12, system="Linux"):
        info = f"linux {arch} {kernel} {cpus} {ram << 30} /data/docker storage"
        with patch.object(viewer, "docker", return_value=info) as docker, \
                patch.object(viewer.platform, "system", return_value=system), \
                patch.object(viewer.platform, "machine", return_value=arch), \
                patch.object(viewer.platform, "release", return_value=kernel), \
                patch.object(viewer, "kvm_version", return_value=api) as kvm, \
                patch.object(viewer.shutil, "disk_usage", return_value=SimpleNamespace(free=space << 30)) as usage, \
                patch("builtins.print"):
            result = viewer.preflight(target)
            docker.assert_called_once()
            self.assertEqual(docker.call_args.args[0], "info")
            if system != "Linux":
                usage.assert_not_called()
                kvm.assert_not_called()
            if target == "ios":
                kvm.assert_not_called()
            return result

    def test_android_preflight(self):
        self.assertEqual(self.host(space=16), 0)
        for args in [{"api": 0}, {"arch": "aarch64"}, {"cpus": 7}, {"ram": 11}, {"space": 15}]:
            with self.subTest(args=args):
                self.assertEqual(self.host(**args), 1)

    def test_ios_preflight(self):
        args = dict(target="ios", arch="aarch64", ram=8, kernel="5.13.0-rc1")
        self.assertEqual(self.host(**args), 0)
        for changes in [{"arch": "x86_64"}, {"kernel": "5.9"}, {"kernel": "unknown"},
                        {"ram": 7}, {"space": 39}, {"system": "Darwin"}]:
            with self.subTest(changes=changes):
                self.assertEqual(self.host(**{**args, **changes}), 1)

    def test_invalid_preflight_does_not_inspect_containers(self):
        with patch.object(viewer.sys, "argv", ["check", "--preflight", "ios", "container"]), \
                patch.object(viewer, "docker") as docker, patch.object(viewer.sys, "stderr"):
            with self.assertRaises(SystemExit) as error:
                viewer.main()
            self.assertEqual(error.exception.code, 2)
            docker.assert_not_called()

    def test_idroid_requires_a_frame(self):
        for status in [b"{}", b"invalid", b'{"connected":true,"frames":0}',
                       b'{"connected":false,"frames":1}', b'{"connected":true,"power":false,"frames":1}']:
            with self.subTest(status=status), patch.object(viewer, "docker", return_value=container()), \
                    patch.object(viewer, "get", side_effect=[b"ok", status]):
                with self.assertRaises(viewer.Pending):
                    viewer.check("test")
        with patch.object(viewer, "docker", return_value=container()), \
                patch.object(viewer, "get", side_effect=[b"ok", b'{"connected":true,"frames":1}']) as get:
            self.assertEqual(viewer.check("test")[1], 18080)
            self.assertEqual(get.call_count, 2)
            get.assert_called_with(18080, "/api/status")

    def test_android_requires_boot_and_unchanged_mapping(self):
        info = container(android=True)
        window = "mCurrentFocus=Window{123 u0 com.android.launcher3/.Launcher}"
        for boot, after in [("0", info), ("1", container(android=True, port=19999))]:
            with patch.object(viewer, "docker", side_effect=[info, boot, window, after]), patch.object(viewer, "get", return_value=b"ok"):
                with self.assertRaises(viewer.Pending):
                    viewer.check("test")
        with patch.object(viewer, "docker", side_effect=[info, "1", "", window, info]) as docker, patch.object(viewer, "get", return_value=b"ok"):
            self.assertEqual(viewer.check("test")[1], 18080)
            self.assertIn("sys.boot_completed", docker.call_args_list[1].args)
            self.assertIn("timeout", docker.call_args_list[1].args)

    def test_android_boot_flag_survives_system_server_crash(self):
        for focus in ["Can't find service: window", "mCurrentFocus=null",
                      "mCurrentFocus=Window{a u0 com.android.settings/.FallbackHome}",
                      "mCurrentFocus=Window{a u0 Application Not Responding: com.android.systemui}"]:
            self.assertFalse(viewer.has_app_window(focus))
        hint = "mCurrentFocus=Window{a u0 ImmersiveModeConfirmation}\n"
        self.assertFalse(viewer.has_app_window(hint))
        self.assertTrue(viewer.has_app_window(hint + "mFocusedApp=ActivityRecord{c u0 com.android.launcher3/.Launcher}"))

    def test_no_public_or_remote_targets(self):
        for host in ["0.0.0.0", "::", "192.0.2.1"]:
            with patch.object(viewer, "docker", return_value=container(host)), patch.object(viewer, "get") as get:
                with self.assertRaises(ValueError):
                    viewer.check("test")
                get.assert_not_called()
        with patch.dict(os.environ, {"DOCKER_HOST": "ssh://other"}, clear=True):
            with self.assertRaises(ValueError):
                viewer.require_local_engine()

    def test_redroid_uses_the_guest_and_rejects_public_adb(self):
        def redroid(address):
            return "cid running redroid/redroid:11.0.0-latest " + json.dumps({
                "8000/tcp": [{"HostIp": "127.0.0.1", "HostPort": "18000"}],
                "5555/tcp": [{"HostIp": address, "HostPort": "5555"}]})
        with patch.object(viewer, "docker", return_value=redroid("0.0.0.0")), patch.object(viewer, "get") as get:
            with self.assertRaisesRegex(ValueError, "ADB"):
                viewer.check("android")
            get.assert_not_called()
        info = redroid("127.0.0.1")
        with patch.object(viewer, "docker", side_effect=[info, "1", info]) as docker, \
                patch.object(viewer, "get", return_value=b"ok"):
            self.assertEqual(viewer.check("android")[1], 18000)
            self.assertEqual(docker.call_args_list[1].args, ("exec", "cid", "getprop", "sys.boot_completed"))

    def test_redirect_is_not_followed(self):
        with patch.object(viewer.http.client, "HTTPConnection") as http:
            client = http.return_value
            client.getresponse.return_value.status = 302
            with self.assertRaises(viewer.Pending):
                viewer.get(8080, "/")
            client.request.assert_called_once_with("GET", "/")
            client.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
