#!/usr/bin/python3
# test_component_cli.py
# -*- coding: utf-8 -*-
#
# The python script in this file tests the scripts which make the various parts
# of a precession planisphere.
#
# Copyright (C) 2014-2027 Dominic Ford <https://dcford.org.uk/>
#
# This code is free software; you can redistribute it and/or modify it under
# the terms of the GNU General Public License as published by the Free Software
# Foundation; either version 3 of the License, or (at your option) any later
# version.
#
# You should have received a copy of the GNU General Public License along with
# this file; if not, write to the Free Software Foundation, Inc., 51 Franklin
# Street, Fifth Floor, Boston, MA  02110-1301, USA

# ----------------------------------------------------------------------------

"""
Test that each component of the precession planisphere can be rendered individually from the command line.
"""

import os
import subprocess
import sys
import tempfile
import unittest

from typing import List
from xml.etree import ElementTree

# The scripts must be run from the directory which contains them, since they use relative paths to read their data
root_path: str = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

# The XML namespace used by all the elements in SVG files
svg_namespace: str = "{http://www.w3.org/2000/svg}"


class TestComponentCommandLine(unittest.TestCase):
    """
    Test the command-line interfaces of the scripts which render each component of the planisphere.
    """

    @staticmethod
    def run_script(script: str, *options: str) -> subprocess.CompletedProcess:
        """
        Run one of the scripts which renders a component of the planisphere.

        :param script:
            The filename of the script to run.
        :param options:
            The command-line options to pass to the script.
        :return:
            The completed process, including its exit status and output
        """
        return subprocess.run([sys.executable, script, *options], cwd=root_path, capture_output=True, text=True)

    def render_paths(self, script: str, *options: str) -> List[str]:
        """
        Render a component of the planisphere in SVG format, and return the paths which were drawn.

        :param script:
            The filename of the script to run.
        :param options:
            Additional command-line options to pass to the script.
        :return:
            List of the path descriptions in the SVG file
        """
        with tempfile.TemporaryDirectory() as output_path:
            filename: str = os.path.join(output_path, "component")
            result: subprocess.CompletedProcess = self.run_script(script, "--format", "svg", "--output", filename,
                                                                  *options)
            self.assertEqual(result.returncode, 0, msg=result.stderr)

            root: ElementTree.Element = ElementTree.parse("{}.svg".format(filename)).getroot()

        self.assertEqual(root.tag, "{}svg".format(svg_namespace))
        paths: List[str] = [item.attrib['d'] for item in root.iter("{}path".format(svg_namespace)) if
                            'd' in item.attrib]
        self.assertTrue(paths)
        return paths

    def test_hemispheres(self) -> None:
        """
        Test that the holder and star wheel can be rendered for both hemispheres, and that these are different.
        """
        script: str
        for script in ("holder.py", "starwheel.py"):
            with self.subTest(script=script):
                north: List[str] = self.render_paths(script)
                south: List[str] = self.render_paths(script, "--southern")
                self.assertNotEqual(north, south)

    def test_ra_dec_grid(self) -> None:
        """
        Test that the RA/Dec grid can be rendered, and that it rejects the option to select a hemisphere.
        """
        self.render_paths("ra_dec.py")

        result: subprocess.CompletedProcess = self.run_script("ra_dec.py", "--southern")
        self.assertEqual(result.returncode, 2)
        self.assertIn("unrecognized arguments: --southern", result.stderr)


# If executed as a script, run all unit tests immediately
if __name__ == "__main__":
    unittest.main()
