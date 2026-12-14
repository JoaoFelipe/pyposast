#!/usr/bin/env python
import subprocess
import sys
import os
from email.parser import Parser
import setuptools

def get_version():
    """Use git describe to get version from tag"""
    pkg_info = os.path.join(os.path.dirname(__file__), "PKG-INFO")
    if os.path.isfile(pkg_info):
        with open(pkg_info) as metadata:
            version = Parser().parse(metadata, headersonly=True).get("Version")
        if version:
            return version
    proc = subprocess.Popen(
        ("git", "describe", "--tag", "--always"),
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT
    )
    output, _ = proc.communicate()
    result = output.decode("utf-8").strip()
    if proc.returncode != 0:
        sys.stderr.write(
            ">>> Git Describe Error:\n    " +
            result
        )
        return "1+unknown"
    split = result.split("-", 1)
    version = "+".join(split).replace("-", ".")

    if len(split) > 1:
        sys.stderr.write(
            ">>> Please verify the commit tag:\n    " +
            version + "\n"
        )
    return version


if __name__ == "__main__":
    setuptools.setup(
        version=get_version()
    )
