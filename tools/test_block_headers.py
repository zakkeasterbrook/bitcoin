import io
import struct
import unittest
from block_headers import headers, MAGIC, block_hash
from sha256_header import HEADER

class Tests(unittest.TestCase):
    def test_record(self):
        block = HEADER + b'\x00'
        self.assertEqual(list(headers(io.BytesIO(MAGIC + struct.pack('<I',len(block)) + block))), [HEADER])
        self.assertEqual(block_hash(HEADER), '000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f')
    def test_truncated(self):
        with self.assertRaises(EOFError):
            list(headers(io.BytesIO(MAGIC + struct.pack('<I',81) + HEADER)))
    def test_invalid_magic(self):
        with self.assertRaises(ValueError):
            list(headers(io.BytesIO(b'bad!'+struct.pack('<I',81))))

if __name__ == '__main__':
    unittest.main()
