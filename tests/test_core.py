import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from mc_local_manager.cli import main
from mc_local_manager.core import Config, check, initialize, load_config, run


class ManagerTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.server = self.root / "server"
        self.config = Config("server.jar", 1024, 2048)

    def test_init_does_not_accept_eula(self):
        initialize(self.server, self.config)
        self.assertEqual(load_config(self.server), self.config)
        self.assertIn("eula=false", (self.server / "eula.txt").read_text(encoding="utf-8"))
        with self.assertRaises(FileExistsError):
            initialize(self.server, self.config)

    def test_invalid_memory_rejected(self):
        with self.assertRaisesRegex(ValueError, "min_memory_mb"):
            Config("server.jar", True, 2048).validate()
        with self.assertRaisesRegex(ValueError, "cannot exceed"):
            Config("server.jar", 4096, 2048).validate()

    def test_check_reports_missing_prerequisites(self):
        initialize(self.server, self.config)
        with patch("mc_local_manager.core._java_found", return_value=False):
            problems = check(self.server, self.config)
        self.assertEqual(len(problems), 3)

    def test_run_uses_argument_list_and_server_directory(self):
        initialize(self.server, self.config)
        (self.server / "server.jar").write_bytes(b"dummy")
        (self.server / "eula.txt").write_text("eula=true\n", encoding="utf-8")
        with patch("mc_local_manager.core._java_found", return_value=True), patch(
            "mc_local_manager.core.subprocess.call", return_value=0
        ) as called:
            self.assertEqual(run(self.server, self.config), 0)
        args, kwargs = called.call_args
        self.assertEqual(args[0][1:4], ["-Xms1024M", "-Xmx2048M", "-jar"])
        self.assertEqual(args[0][-1], "nogui")
        self.assertEqual(kwargs["cwd"], self.server)

    def test_config_rejects_unknown_keys(self):
        self.server.mkdir()
        (self.server / "mclocal.json").write_text(json.dumps({**self.config.__dict__, "surprise": 1}), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "unknown config"):
            load_config(self.server)

    def test_cli_check_exit_status(self):
        self.assertEqual(main(["init", str(self.server)]), 0)
        self.assertEqual(main(["check", str(self.server)]), 1)
        self.assertEqual(main(["plan", str(self.server)]), 0)


if __name__ == "__main__":
    unittest.main()
