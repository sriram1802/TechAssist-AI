import unittest
from analyzer.error_detector import detect_error

class TestErrorDetector(unittest.TestCase):
    def test_classifies_levels(self):
        self.assertEqual(detect_error("ERROR database failed"), "Error")
        self.assertEqual(detect_error("CRITICAL server down"), "Critical")
        self.assertEqual(detect_error("WARNING high memory"), "Warning")
        self.assertEqual(detect_error("INFO started"), "Information")

if __name__ == "__main__":
    unittest.main()
