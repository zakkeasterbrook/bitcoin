"""Cross-check both the general tie-break proof and its archived C++ fixture."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

AUDIT = Path(__file__).resolve().parents[1] / 'chain-analysis' / 'four-rewards'


class FourRewards(unittest.TestCase):
    def test_all_eligible_coinbases(self):
        result = subprocess.check_output([sys.executable, '-B', str(AUDIT / 'proof.py')])
        self.assertIn(b'2^400', result)

    @unittest.skipUnless(shutil.which('g++'), 'C++17 compiler unavailable')
    def test_reference_code(self):
        subprocess.run([sys.executable, '-B', str(AUDIT / 'replay.py')], check=True)

    def test_tables(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / 'study'
            shutil.copytree(AUDIT, copy)
            tables = ['audit.csv', 'solutions.csv', 'wallet-cases.csv']
            for name in tables:
                (copy / name).unlink()
            output = subprocess.check_output([sys.executable, '-B', str(copy / 'joint.py')],
                                             text=True)
            self.assertEqual(output, (AUDIT / 'report.txt').read_text())
            for name in tables:
                self.assertEqual((copy / name).read_text(), (AUDIT / name).read_text())
