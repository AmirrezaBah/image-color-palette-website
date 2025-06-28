from flask import Flask, render_template, url_for, send_from_directory
from flask_bootstrap import Bootstrap5
from flask_wtf import FlaskForm
from flask_wtf.file import FileRequired, FileAllowed
from wtforms import FileField, SubmitField
from werkzeug.utils import secure_filename
from PIL import Image
import os
import datetime as dt
import numpy as np
from sklearn.cluster import KMeans

year = dt.datetime.now().year

app = Flask(__name__)
bootstrap = Bootstrap5(app)
app.config["SECRET_KEY"] = os.getenv('SECRET_KEY')
app.config['UPLOAD_FOLDER'] = 'static/uploads'
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

class UploadForm(FlaskForm):
    upload_img = FileField(label='Upload Your Image File',
                           validators=[FileAllowed(['jpg', 'jpeg', 'png'],
                                                   'The File Type is not Supported.\n'
                                                   'Only .jpg and .jpeg Files are Allowed.'),
                                       FileRequired(message='Uploaded File Cannot be Empty.')])
    extract_colors = SubmitField(label='Extract Color Palette')

def hex_to_rgb(hex_code):
  return tuple(int(hex_code[i:i + 2], 16) for i in (0, 2, 4))

@app.route('/get-uploaded-image/<filename>')
def get_uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/', methods=['GET', 'POST'])
def homepage():
    upload_img_form = UploadForm()
    uploaded_file_url = None
    all_colors_zipped = None
    if upload_img_form.validate_on_submit():
        for file_name in os.listdir(app.config['UPLOAD_FOLDER']):
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], file_name)
            if os.path.isfile(file_path):
                os.remove(file_path)
        file = upload_img_form.upload_img.data
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        uploaded_file_url = url_for('get_uploaded_file', filename=filename)
        image = Image.open(file_path)
        image = image.convert('RGB')
        image_array = np.array(image)

        pixels = image_array.reshape(-1, 3)
        kmeans = KMeans(n_clusters = 10,
                        random_state = 0)
        labels = kmeans.fit_predict(pixels)
        centers = kmeans.cluster_centers_
        color_counts = {}
        for label in np.unique(labels):
            color = tuple(centers[label].astype(int))
            color_counts[color] = np.count_nonzero(labels == label)
        sorted_colors = sorted(color_counts.items(), key=lambda x: x[1], reverse=True)
        dominant_colors = [color for color, count in sorted_colors[:10]]
        dominant_colors_hex = ['#%02x%02x%02x' % color for color in dominant_colors]
        dominant_colors_rgb = []
        for hex_color_code in dominant_colors_hex:
            dominant_colors_rgb.append(hex_to_rgb(hex_code = hex_color_code.lstrip('#')))
        all_colors_zipped = zip(dominant_colors_rgb, dominant_colors_hex)


    return render_template('index.html', year=year,
                           form=upload_img_form, img_url=uploaded_file_url,
                           colors = all_colors_zipped)

if __name__ == "__main__":
    app.run(debug=True)