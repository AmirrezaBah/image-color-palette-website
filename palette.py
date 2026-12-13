"""Extract an approximate dominant-color palette from a bounded image sample."""

import numpy as np
from PIL import Image, ImageOps
from sklearn.cluster import KMeans

MAX_PIXELS = 16_000_000
MAX_COLORS = 10
SAMPLE_SIZE = 200


def load_image(stream):
    with Image.open(stream) as source:
        if source.format not in ('JPEG', 'PNG'):
            raise ValueError('Only JPEG and PNG images are supported.')
        if source.width * source.height > MAX_PIXELS:
            raise ValueError('Image exceeds the 16 megapixel limit.')
        image = ImageOps.exif_transpose(source).convert('RGBA')
        # Composite transparency onto the same white background used for the preview.
        background = Image.new('RGBA', image.size, 'white')
        return Image.alpha_composite(background, image).convert('RGB')


def extract_palette(image):
    sample = image.copy()
    sample.thumbnail((SAMPLE_SIZE, SAMPLE_SIZE), Image.Resampling.NEAREST)
    pixels = np.asarray(sample.convert('RGB')).reshape(-1, 3)
    unique = np.unique(pixels, axis=0)
    count = min(MAX_COLORS, len(unique))
    if count == 0:
        return []

    model = KMeans(n_clusters=count, random_state=0, n_init=10)
    labels = model.fit_predict(pixels)
    frequencies = np.bincount(labels, minlength=count)
    colors = {}
    for center, frequency in zip(model.cluster_centers_, frequencies):
        if frequency:
            rgb = tuple(int(value) for value in np.clip(np.rint(center), 0, 255))
            colors[rgb] = colors.get(rgb, 0) + int(frequency)

    ranked = sorted(colors, key=lambda rgb: (-colors[rgb], rgb))
    return [(rgb, '#%02x%02x%02x' % rgb) for rgb in ranked]
