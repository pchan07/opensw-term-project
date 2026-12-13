import unittest
import cv2
import numpy as np
from notescan import (
    build_organized_sheet,
    deskew_and_enhance,
    detect_shapes_and_blocks,
    elements_to_json_bytes,
    load_and_resize,
)


class TestNoteScan(unittest.TestCase):
    def test_load_and_resize_limits_max_side(self):
        img = np.full((2000, 1000, 3), 255, dtype=np.uint8)
        ok, buf = cv2.imencode(".png", img)
        self.assertTrue(ok)

        resized = load_and_resize(buf.tobytes(), max_side=640)
        self.assertEqual(max(resized.shape[:2]), 640)

    def test_detect_shapes_and_export(self):
        canvas = np.full((600, 800, 3), 255, dtype=np.uint8)
        cv2.rectangle(canvas, (80, 80), (260, 220), (0, 0, 0), 3)
        cv2.circle(canvas, (520, 150), 70, (0, 0, 0), 3)

        enhanced = deskew_and_enhance(canvas, mode="clean", auto_crop=False)
        elements = detect_shapes_and_blocks(enhanced, min_area=1000)
        self.assertGreaterEqual(len(elements), 2)

        sheet = build_organized_sheet(enhanced, elements)
        self.assertEqual(sheet.shape, enhanced.shape)

        raw_json = elements_to_json_bytes(elements).decode("utf-8")
        self.assertIn("total_elements", raw_json)


if __name__ == "__main__":
    unittest.main()
