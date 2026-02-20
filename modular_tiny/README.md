Modular tiny OCR demo

- Lightweight Flask app demonstrating OCR extraction of uploaded files.
- Uses Tesseract via pytesseract and pdf2image to convert PDFs to images.

How to run (Windows PowerShell):

1. Create a virtual environment and activate:

```powershell
py -3.12 -m venv .venv; .\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Install Tesseract OCR for Windows: https://github.com/tesseract-ocr/tesseract

4. Run the app:

```powershell
py -3.12 app.py
```

5. Open http://127.0.0.1:5000 in a browser, upload a PDF/image and click Open to see extracted text.

Notes:
- This is a minimal demo. The full project codebase contains more features (DB, user auth, classification).
