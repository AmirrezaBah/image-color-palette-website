import base64
import datetime as dt
import io
import os
import secrets

from flask import Flask, render_template, request
from flask_bootstrap import Bootstrap5
from flask_wtf import FlaskForm, CSRFProtect
from flask_wtf.file import FileRequired, FileAllowed
from wtforms import FileField, SubmitField
from PIL import Image

from palette import load_image, extract_palette

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY') or secrets.token_hex(32)
app.config['MAX_CONTENT_LENGTH'] = 8 * 1024 * 1024
Bootstrap5(app)
CSRFProtect(app)


class UploadForm(FlaskForm):
    upload_img = FileField('Upload your image', validators=[
        FileRequired(message='Choose an image file.'),
        FileAllowed(['jpg', 'jpeg', 'png'], 'Only JPEG and PNG files are supported.')
    ])
    extract_colors = SubmitField('Extract Color Palette')


def render_page(form, img_url=None, colors=None, error=None):
    return render_template('index.html', year=dt.datetime.now().year,
                           form=form, img_url=img_url, colors=colors, error=error)


@app.errorhandler(413)
def too_large(error):
    return render_page(UploadForm(formdata=None),
                       error='The upload request exceeds the 8 MiB limit.'), 413


@app.route('/', methods=['GET', 'POST'])
def homepage():
    form = UploadForm()
    if form.validate_on_submit():
        try:
            image = load_image(form.upload_img.data.stream)
            colors = extract_palette(image)

            # Embed a bounded preview in the response instead of retaining uploads.
            image.thumbnail((600, 600), Image.Resampling.LANCZOS)
            preview = io.BytesIO()
            image.save(preview, format='PNG')
            img_url = 'data:image/png;base64,' + base64.b64encode(preview.getvalue()).decode('ascii')
        except (OSError, ValueError, Image.DecompressionBombError) as error:
            app.logger.info('Image processing rejected: %s', type(error).__name__)
            return render_page(form, error='Unable to process this image. Use a valid JPEG or PNG of at most 16 megapixels.'), 400
        return render_page(form, img_url=img_url, colors=colors)

    return render_page(form), 400 if request.method == 'POST' else 200


if __name__ == '__main__':
    app.run()
