import tempfile
import unittest
from pathlib import Path
from analyzer.log_parser import parse_log_file

class TestLogParser(unittest.TestCase):
    def test_reads_nonempty_lines(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.log"
            path.write_text(" INFO started \n\n ERROR failed \n", encoding="utf-8")
            self.assertEqual(parse_log_file(path), ["INFO started", "ERROR failed"])

if __name__ == "__main__":
    unittest.main()
