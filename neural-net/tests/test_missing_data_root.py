# SPDX-License-Identifier: MIT
"""Training must exit non-zero when the data root is unset."""
import os
import subprocess
import sys
import unittest

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC = os.path.join(REPO_ROOT, "neural-net", "src")
CONFIG = os.path.join(REPO_ROOT, "neural-net", "configs", "gear.yaml")


class MissingDataRootTest(unittest.TestCase):
    def test_train_without_data_root_exits_nonzero(self):
        env = os.environ.copy()
        env.pop("SINGLEARN_DATA_ROOT", None)
        pythonpath = env.get("PYTHONPATH", "")
        env["PYTHONPATH"] = SRC if not pythonpath else SRC + os.pathsep + pythonpath
        proc = subprocess.run(
            [
                sys.executable,
                "-m",
                "lss_nn.cli",
                "--config",
                CONFIG,
                "--mode",
                "train",
            ],
            cwd=REPO_ROOT,
            env=env,
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(proc.returncode, 0, proc.stderr)
        combined = proc.stderr + proc.stdout
        self.assertIn("--data-root", combined)
        self.assertIn("SINGLEARN_DATA_ROOT", combined)
        self.assertIn("gear.yaml", combined)
        self.assertNotIn("/home/zxh/gitea/dataset", combined)


if __name__ == "__main__":
    unittest.main()
