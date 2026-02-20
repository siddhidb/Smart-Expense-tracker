import os
import shutil
from PIL import Image
import pytesseract
from pdf2image import convert_from_bytes

TESSERACT_AVAILABLE = False

def get_tesseract_cmd():
    env = os.environ.get('TESSERACT_CMD') or os.environ.get('TESSERACT_PATH')
    if env and os.path.isfile(env):
        return env
    common = [r"C:\Program Files\Tesseract-OCR\tesseract.exe", r"C:\Tesseract-OCR\tesseract.exe"]
    for p in common:
        if os.path.isfile(p):
            return p
    which = shutil.which('tesseract')
    return which


def configure_tesseract():
    global TESSERACT_AVAILABLE
    cmd = get_tesseract_cmd()
    if cmd:
        pytesseract.pytesseract.tesseract_cmd = cmd
        TESSERACT_AVAILABLE = True
        print(f"Using tesseract executable: {cmd}")
    else:
        TESSERACT_AVAILABLE = False
        print('Tesseract not found; OCR disabled')


def extract_text_from_image(path):
    if not TESSERACT_AVAILABLE:
        return ''
    try:
        return pytesseract.image_to_string(Image.open(path))
    except Exception as e:
        print('Image OCR error', e)
        return ''


def extract_text_from_pdf(path):
    if not TESSERACT_AVAILABLE:
        return ''
    try:
        images = convert_from_bytes(open(path, 'rb').read())
        text = ''
        for img in images:
            text += pytesseract.image_to_string(img)
        return text
    except Exception as e:
        print('PDF OCR error', e)
        return ''
