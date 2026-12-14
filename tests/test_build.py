# Copyright (c) 2015 Universidade Federal Fluminense (UFF)
# This file is part of PyPosAST.
# Please, consult the license terms in the LICENSE file.

import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
import zipfile
from email.parser import Parser

try:
    import build
except ImportError:
    build = None


@unittest.skipUnless(build, "the build frontend is not installed")
class TestBuild(unittest.TestCase):

    def test_sdist_and_wheel_metadata(self):
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        temp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, temp)
        for name in ("pyproject.toml", "setup.py", "setup.cfg", "LICENSE", "README.md"):
            shutil.copy(os.path.join(root, name), temp)
        shutil.copytree(os.path.join(root, "pyposast"), os.path.join(temp, "pyposast"),
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))

        def git(*args):
            subprocess.check_call(("git",) + args, cwd=temp, stdout=subprocess.PIPE)

        git("init", "-q")
        git("add", ".")
        git("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
            "commit", "-qm", "test")
        git("tag", "1.6.3")
        output = subprocess.check_output(
            (sys.executable, "-m", "build", "--no-isolation"),
            cwd=temp, stderr=subprocess.STDOUT
        ).decode("utf-8")
        self.assertNotIn("warning", output.lower())
        self.assertNotIn("Git Describe Error", output)

        dist = os.path.join(temp, "dist")
        self.assertEqual(sorted(os.listdir(dist)), [
            "pyposast-1.6.3-py2.py3-none-any.whl", "pyposast-1.6.3.tar.gz"
        ])
        with tarfile.open(os.path.join(dist, "pyposast-1.6.3.tar.gz")) as archive:
            sdist_metadata = archive.extractfile("pyposast-1.6.3/PKG-INFO").read()
        with zipfile.ZipFile(os.path.join(dist, "pyposast-1.6.3-py2.py3-none-any.whl")) as archive:
            wheel_metadata = archive.read("pyposast-1.6.3.dist-info/METADATA")
            wheel_tags = archive.read("pyposast-1.6.3.dist-info/WHEEL").decode("utf-8")
            self.assertIn("pyposast-1.6.3.dist-info/licenses/LICENSE", archive.namelist())
        for metadata in (sdist_metadata, wheel_metadata):
            parsed = Parser().parsestr(metadata.decode("utf-8"), headersonly=True)
            self.assertEqual(parsed["Version"], "1.6.3")
            self.assertEqual(parsed["License-Expression"], "MIT")
        self.assertIn("Tag: py2-none-any", wheel_tags)
        self.assertIn("Tag: py3-none-any", wheel_tags)
