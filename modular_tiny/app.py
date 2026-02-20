import os
from flask import Flask, render_template, request, redirect, url_for, send_file
from file_utils import configure_tesseract, TESSERACT_AVAILABLE, extract_text_from_image, extract_text_from_pdf
from ocr import extract_text_from_pdf as ocr_extract_pdf

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = os.path.abspath('uploads')
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Ensure tesseract is configured
configure_tesseract()

@app.route('/')
def index():
    files = [f for f in os.listdir(app.config['UPLOAD_FOLDER']) if os.path.isfile(os.path.join(app.config['UPLOAD_FOLDER'], f))]
    return render_template('index.html', files=files)

@app.route('/upload', methods=['POST'])
def upload():
    f = request.files.get('file')
    if not f:
        return redirect(url_for('index'))
    fname = f.filename
    target = os.path.join(app.config['UPLOAD_FOLDER'], fname)
    f.save(target)
    return redirect(url_for('index'))

@app.route('/extract/<path:filename>')
def extract(filename):
    path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if not os.path.exists(path):
        return 'File not found', 404
    ext = filename.rsplit('.', 1)[-1].lower()
    if ext == 'pdf':
        text = ocr_extract_pdf(path)
    else:
        text = extract_text_from_image(path)
    return render_template('extracted.html', filename=filename, text=text)

if __name__ == '__main__':
    app.run(debug=True)
