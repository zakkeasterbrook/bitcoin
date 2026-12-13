"""Run the subsecond historical proof with the existing archive checks."""
import subprocess
import sys
import unittest
from pathlib import Path


class Block18233Test(unittest.TestCase):
    def test_interval_and_archive(self):
        audit = Path(__file__).resolve().parents[1] / "chain-analysis" / "block-18233"
        subprocess.run([sys.executable, "-B", str(audit / "verify.py")], check=True)
