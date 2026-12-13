import io
import unittest
from unittest.mock import patch

from PIL import Image
from palette import extract_palette, load_image


class PaletteTests(unittest.TestCase):
    def test_single_pixel(self):
        self.assertEqual(extract_palette(Image.new('RGB', (1, 1), 'red')),
                         [((255, 0, 0), '#ff0000')])

    def test_frequency_order(self):
        image = Image.new('RGB', (20, 10), 'red')
        image.paste('blue', (15, 0, 20, 10))
        self.assertEqual(extract_palette(image),
                         [((255, 0, 0), '#ff0000'), ((0, 0, 255), '#0000ff')])

    def test_cluster_limit_and_repeatability(self):
        image = Image.new('RGB', (16, 1))
        image.putdata([(i * 16, i * 8, i * 4) for i in range(16)])
        palette = extract_palette(image)
        self.assertEqual(len(palette), 10)
        self.assertEqual(palette, extract_palette(image))
        for rgb, hex_code in palette:
            self.assertEqual(hex_code, '#%02x%02x%02x' % rgb)

    def test_transparency(self):
        stream = io.BytesIO()
        Image.new('RGBA', (2, 2), (255, 0, 0, 0)).save(stream, format='PNG')
        stream.seek(0)
        self.assertEqual(extract_palette(load_image(stream)),
                         [((255, 255, 255), '#ffffff')])

    def test_invalid_format(self):
        stream = io.BytesIO()
        Image.new('RGB', (2, 2)).save(stream, format='GIF')
        stream.seek(0)
        with self.assertRaises(ValueError):
            load_image(stream)

    def test_pixel_limit(self):
        stream = io.BytesIO()
        Image.new('RGB', (4, 4)).save(stream, format='PNG')
        stream.seek(0)
        with patch('palette.MAX_PIXELS', 10), self.assertRaises(ValueError):
            load_image(stream)

    def test_corrupt_image(self):
        with self.assertRaises(OSError):
            load_image(io.BytesIO(b'not an image'))


if __name__ == '__main__':
    unittest.main()
