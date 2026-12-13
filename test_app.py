import io
import unittest

from PIL import Image
from main import app


def png_file():
    stream = io.BytesIO()
    Image.new('RGB', (10, 10), 'red').save(stream, format='PNG')
    stream.seek(0)
    return stream


class UploadTests(unittest.TestCase):
    def setUp(self):
        old = {key: app.config[key] for key in ('TESTING', 'WTF_CSRF_ENABLED', 'MAX_CONTENT_LENGTH')}
        self.addCleanup(app.config.update, old)
        app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
        self.client = app.test_client()

    def test_homepage(self):
        self.assertEqual(self.client.get('/').status_code, 200)

    def test_valid_image(self):
        response = self.client.post('/', data={'upload_img': (png_file(), 'red.png')})
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'#ff0000', response.data)
        self.assertIn(b'data:image/png;base64,', response.data)

    def test_missing_image(self):
        self.assertEqual(self.client.post('/', data={}).status_code, 400)

    def test_unsupported_extension(self):
        response = self.client.post('/', data={'upload_img': (png_file(), 'red.txt')})
        self.assertEqual(response.status_code, 400)

    def test_invalid_image(self):
        response = self.client.post('/', data={'upload_img': (io.BytesIO(b'invalid'), 'fake.png')})
        self.assertEqual(response.status_code, 400)

    def test_upload_limit(self):
        app.config['MAX_CONTENT_LENGTH'] = 512
        response = self.client.post('/', data={'upload_img': (io.BytesIO(b'x' * 1024), 'large.png')})
        self.assertEqual(response.status_code, 413)

    def test_csrf_required(self):
        app.config['WTF_CSRF_ENABLED'] = True
        response = self.client.post('/', data={'upload_img': (png_file(), 'red.png')})
        self.assertEqual(response.status_code, 400)


if __name__ == '__main__':
    unittest.main()
