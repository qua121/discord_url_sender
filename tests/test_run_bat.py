"""Tests for run.bat, which run only on Windows.

run.bat is copied next to a small main.py that opens no window, and Anaconda is replaced
by a fake activate.bat in a temporary user folder.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RUN_BAT = Path(__file__).resolve().parent.parent / "run.bat"
ACTIVATED = "@echo off\necho activated {name} %1\nset CONDA_DEFAULT_ENV=%1\n"


@unittest.skipUnless(os.name == "nt", "run.bat runs only on Windows")
class RunBatTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.home = self.root / "home"
        self.home.mkdir()
        self.elsewhere = self.root / "elsewhere"
        self.elsewhere.mkdir()

        self.app = self.root / "my app"
        (self.app / "src").mkdir(parents=True)
        shutil.copy(RUN_BAT, self.app)
        (self.app / "src" / "main.py").write_text("import os\nprint('main.py in', os.getcwd())\n")

    def install(self, name, activate=ACTIVATED):
        scripts = self.home / name / "Scripts"
        scripts.mkdir(parents=True)
        (scripts / "activate.bat").write_text(activate.replace("{name}", name))

    def run_bat(self, folder=None):
        """Run run.bat from another folder and return its exit code and output."""
        env = {**os.environ, "USERPROFILE": str(self.home),
               "PATH": f"{Path(sys.executable).parent};{os.environ['PATH']}"}
        env.pop("CONDA_DEFAULT_ENV", None)
        result = subprocess.run(
            [str(self.app / "run.bat")], cwd=folder or self.elsewhere, env=env, timeout=30,
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, errors="replace")
        return result.returncode, result.stdout

    def assert_started(self, output):
        self.assertIn(f"main.py in {self.app / 'src'}", output)

    def test_starts_from_its_own_folder(self):
        self.install("anaconda3")
        _, output = self.run_bat(self.app)
        self.assertIn("activated anaconda3 discord_url_sender", output)
        self.assert_started(output)

    def test_starts_from_another_folder(self):
        self.install("anaconda3")
        self.assert_started(self.run_bat()[1])

    def test_uses_miniconda_when_there_is_no_anaconda(self):
        self.install("miniconda3")
        _, output = self.run_bat()
        self.assertIn("activated miniconda3 discord_url_sender", output)
        self.assert_started(output)

    def test_prefers_anaconda(self):
        self.install("anaconda3")
        self.install("miniconda3")
        _, output = self.run_bat()
        self.assertIn("activated anaconda3", output)
        self.assertNotIn("activated miniconda3", output)

    def test_stops_without_conda(self):
        code, output = self.run_bat()
        self.assertEqual(code, 1, output)
        self.assertIn("Anaconda or Miniconda was not found", output)
        self.assertNotIn("main.py in", output)

    def test_stops_when_the_environment_is_missing(self):
        self.install("anaconda3", "@exit /b 1\n")
        code, output = self.run_bat()
        self.assertEqual(code, 1, output)
        self.assertIn('Could not activate the conda environment "discord_url_sender"', output)
        self.assertNotIn("main.py in", output)

    def test_starts_when_the_environment_is_active_despite_an_error_code(self):
        self.install("anaconda3", ACTIVATED + "exit /b 1\n")
        self.assert_started(self.run_bat()[1])


if __name__ == "__main__":
    unittest.main()
