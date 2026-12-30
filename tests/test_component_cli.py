import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path


class ComponentCLITests(unittest.TestCase):
    def render(self, script, directory, name, *flags):
        output = Path(directory) / name
        result = subprocess.run(
            [sys.executable, script, '--format', 'svg', '--output', str(output), *flags],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        svg = output.with_suffix('.svg').read_bytes()
        root = ET.fromstring(svg)
        self.assertEqual(root.tag, '{http://www.w3.org/2000/svg}svg')
        paths = [element.attrib['d'] for element in root.iter('{http://www.w3.org/2000/svg}path')
                 if 'd' in element.attrib]
        self.assertTrue(paths)
        return paths

    def test_holder_default_and_southern(self):
        with tempfile.TemporaryDirectory() as tmp:
            north = self.render('holder.py', tmp, 'north')
            south = self.render('holder.py', tmp, 'south', '--southern')
            self.assertNotEqual(north, south)

    def test_starwheel_default_and_southern(self):
        with tempfile.TemporaryDirectory() as tmp:
            north = self.render('starwheel.py', tmp, 'north')
            south = self.render('starwheel.py', tmp, 'south', '--southern')
            self.assertNotEqual(north, south)

    def test_ra_dec_grid_still_renders(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.render('ra_dec.py', tmp, 'grid')
            result = subprocess.run([sys.executable, 'ra_dec.py', '--southern'],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn('unrecognized arguments: --southern', result.stderr)


if __name__ == '__main__':
    unittest.main()
