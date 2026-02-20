from pdf2image import convert_from_bytes
from PIL import Image
import pytesseract


def extract_text_from_pdf(path):
    try:
        images = convert_from_bytes(open(path, 'rb').read())
        text = ''
        for img in images:
            text += pytesseract.image_to_string(img)
        return text
    except Exception as e:
        print('ocr extract error', e)
        return ''
