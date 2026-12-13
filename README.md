# Image Color Palette Website

A Flask web application that extracts dominant colors from uploaded images using K-means clustering. Results are presented as color swatches, RGB tuples and hexadecimal codes alongside an image preview.

## Features

- Upload JPEG or PNG images through a browser.
- Extract up to ten dominant colors using scikit-learn's K-means implementation.
- Rank colors by their estimated frequency and display RGB and HEX values.
- Preserve image aspect ratio in the preview and handle EXIF orientation.
- Validate file contents, request size and image dimensions.
- Process uploads without retaining them as application-managed files on the server.

## Technology stack

| Technology | Purpose |
| --- | --- |
| Python / Flask | Backend and routing |
| Flask-WTF / WTForms | Upload forms and CSRF protection |
| Pillow | Image decoding, orientation and preview resizing |
| NumPy | RGB pixel arrays and cluster frequencies |
| scikit-learn | K-means clustering |
| Jinja2 / Bootstrap-Flask | HTML rendering and responsive interface |

## Installation

Python 3.11 or 3.12 is recommended.

```bash
git clone https://github.com/AmirrezaBah/image-color-palette-website.git
cd image-color-palette-website
python -m venv .venv
```

Activate the environment on Windows (PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
```

Or on Linux/macOS:

```bash
source .venv/bin/activate
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
python -m pip check
```

## Run locally

```bash
python main.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000). Choose a JPEG or PNG image and click **Extract Color Palette**. The resulting swatches and corresponding RGB/HEX codes appear below the preview.

A random secret key is generated for local use unless the `SECRET_KEY` environment variable is set. Use a private persistent key if sessions must survive restarts. Do not commit credentials. Debug mode is off by default.

## Color extraction

1. Pillow validates and decodes the image, applies EXIF orientation, and composites transparent pixels onto white.
2. A proportional nearest-neighbor sample of at most 200 × 200 pixels is converted to an RGB array.
3. K-means groups the sampled pixels into at most ten clusters, limited by the number of distinct sampled colors.
4. Cluster centers are rounded to RGB values. Frequencies of centers that round to the same RGB value are combined.
5. The colors are ordered by sampled frequency and converted to HEX strings.

The algorithm uses a fixed random seed and ten K-means initializations. The palette is approximate: it represents sampled pixels in RGB space rather than a perceptually uniform color space.

## Upload safeguards and limitations

- The HTTP request limit is 8 MiB, including multipart form overhead; decoded images are limited to 16 megapixels.
- Only actual JPEG and PNG image contents are accepted. Animated images are processed as a single frame.
- The displayed preview is bounded to 600 × 600 pixels and embedded in the HTML response. The application does not save new uploads to a public directory or delete other users' files. This is not a guarantee about external server logs, temporary request storage or browser caches.
- Images with few distinct colors may return fewer than ten swatches. Sampling can miss small regions or rare colors.
- This is a local educational application, not a hardened public upload service. Public deployment would require additional resource controls and deployment configuration.

## Project structure

| Path | Responsibility |
| --- | --- |
| `main.py` | Flask routes, upload validation and preview rendering |
| `palette.py` | Image loading and K-means color extraction |
| `templates/index.html` | Upload form and palette display |
| `static/` | Original CSS, JavaScript, favicon and bundled sample |
| `requirements.txt` | Python dependency ranges |
| `test_palette.py` | Image and clustering regression tests |
| `test_app.py` | Flask upload and CSRF regression tests |

## Testing

Run the algorithm tests independently:

```bash
python -m unittest -v test_palette
```

Run the full suite after installing dependencies:

```bash
python -m unittest -v
```

The tests use generated images rather than external files or services.

## Credits

The existing frontend theme and its original attribution are retained in the static assets.

## Author

Amirreza Bahmani
