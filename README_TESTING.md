Testing README

Run unit tests locally (Windows PowerShell):

py -3.12 -m pip install -r requirements-dev.txt
py -3.12 -m pytest -q

Notes:
- Tests mock external dependencies where possible.
- For OCR-related tests you will need Tesseract installed and available on PATH or set TESSERACT_CMD env variable.
