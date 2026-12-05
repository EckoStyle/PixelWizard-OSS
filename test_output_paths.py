import tempfile
import unittest
from pathlib import Path
from output_paths import reserve_output

class OutputTests(unittest.TestCase):
    def test_existing_file_is_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first = reserve_output(root, "photo", 4)
            first.write_bytes(b"original")
            second = reserve_output(root, "photo", 4)
            self.assertNotEqual(first, second)
            self.assertEqual(first.read_bytes(), b"original")
            self.assertEqual(second.name, "photo_x4_1.png")

    def test_original_image_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            original = root / "photo.png"
            original.write_bytes(b"original")
            self.assertNotEqual(reserve_output(root, "photo", 2), original)
            self.assertEqual(original.read_bytes(), b"original")

if __name__ == "__main__":
    unittest.main()
