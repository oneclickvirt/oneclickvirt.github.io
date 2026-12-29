import importlib.util
import json
import os
from pathlib import Path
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
        for boot, after in [("0", info), ("1", container(android=True, port=19999))]:
            with patch.object(viewer, "docker", side_effect=[info, boot, after]), patch.object(viewer, "get", return_value=b"ok"):
                with self.assertRaises(viewer.Pending):
                    viewer.check("test")
        with patch.object(viewer, "docker", side_effect=[info, "1", info]) as docker, patch.object(viewer, "get", return_value=b"ok"):
            self.assertEqual(viewer.check("test")[1], 18080)
            self.assertIn("sys.boot_completed", docker.call_args_list[1].args)
            self.assertIn("timeout", docker.call_args_list[1].args)

    def test_no_public_or_remote_targets(self):
        for host in ["0.0.0.0", "::", "192.0.2.1"]:
            with patch.object(viewer, "docker", return_value=container(host)), patch.object(viewer, "get") as get:
                with self.assertRaises(ValueError):
                    viewer.check("test")
                get.assert_not_called()
        with patch.dict(os.environ, {"DOCKER_HOST": "ssh://other"}, clear=True):
            with self.assertRaises(ValueError):
                viewer.require_local_engine()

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
