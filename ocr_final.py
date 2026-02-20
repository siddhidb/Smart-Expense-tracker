import re
import pandas as pd
import fitz
import pytesseract
from file_utils import TESSERACT_AVAILABLE
from PIL import Image
import uuid
import tempfile
from predict_demo import classify_transactions


def parse_text_to_transactions(text, user_id="U001"):
    """Parse extracted text into a DataFrame of transactions.

    This is a simplified parser that looks for date lines, optional time,
    transaction type (CREDIT/DEBIT), amount, and merchant lines.
    """
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    transactions = []
    i = 0
    while i < len(lines):
        line = lines[i]
        date_match = re.search(r"(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|[A-Za-z]{3}\s+\d{1,2},\s+\d{4})", line)
        if date_match:
            date = date_match.group(1)
            i += 1

            # Optional time
            time = ""
            if i < len(lines) and re.search(r"\d{1,2}:\d{2}(:\d{2})?\s*(AM|PM)?", lines[i], re.IGNORECASE):
                time = lines[i]
                i += 1

            # Transaction type
            txn_type = ""
            if i < len(lines) and lines[i].upper() in ["CREDIT", "DEBIT"]:
                txn_type = lines[i].upper()
                i += 1

            # Amount
            amount = ""
            if i < len(lines):
                amount_line = lines[i]
                amount_match = re.search(r"[\₹$€]?\s*([\d,]+\.?\d*)", amount_line)
                if amount_match:
                    amount = amount_match.group(1).replace(',', '')
                    i += 1

            # Merchant
            merchant = "Unknown Merchant"
            while i < len(lines):
                check_line = lines[i]
                if re.search(r"(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|[A-Za-z]{3}\s+\d{1,2},\s+\d{4})", check_line):
                    break
                if check_line.upper() in ["CREDIT", "DEBIT"]:
                    break
                if re.search(r"[\₹$€]?\s*([\d,]+\.?\d*)", check_line):
                    break
                if check_line.strip():
                    merchant = check_line
                    i += 1
                    break
                i += 1

            if date and txn_type and amount:
                transaction_id = str(uuid.uuid4())[:8]
                transactions.append([
                    transaction_id,
                    user_id,
                    merchant,
                    float(amount),
                    f"{date} {time}".strip(),
                    txn_type
                ])
        else:
            i += 1

    df = pd.DataFrame(transactions, columns=[
        "Transaction_ID", "User_ID", "Merchant/Source", "Amount", "Date/Timestamp", "Type"
    ])
    return df

# Tesseract configuration is handled in `file_utils.configure_tesseract()` which
# runs on import and sets `TESSERACT_AVAILABLE`; we only need to check availability here.

def run_ocr(pdf_path, user_id="U001", user_folder=None):
    all_lines = []

    # Step 1: Extract text from PDF
    doc = fitz.open(pdf_path)
    for page_num in range(len(doc)):
        page = doc[page_num]
        text = page.get_text("text")
        if not text.strip():  # fallback to OCR
            pix = page.get_pixmap()
            img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            text = pytesseract.image_to_string(img)
        for line in text.split("\n"):
            line = line.strip()
            if line:
                all_lines.append(line)

    print(f"\n--- First 50 OCR lines ---")
    for l in all_lines[:50]:
        print(l)

    # Step 2: Parse transactions using helper
    # Convert lines into a single text blob and use parser
    text_blob = "\n".join(all_lines)
    from ocr_final import parse_text_to_transactions  # local import if module reloaded
    df = parse_text_to_transactions(text_blob, user_id=user_id)

    # Step 3: Save transactions.csv
    # df is already produced by parse_text_to_transactions

    # Write transactions to a temporary file (don't pollute user's upload folder)
    tmpf = tempfile.NamedTemporaryFile(delete=False, suffix='.csv')
    transactions_csv_path = tmpf.name
    tmpf.close()
    df.to_csv(transactions_csv_path, index=False)

    print(f"\n✅ Extraction complete. Transactions found: {len(df)}")
    print(f"✅ All transactions saved to: {transactions_csv_path}")
    if df.empty:
        print("⚠️ No transactions detected in the uploaded document.")
    else:
        print(df.head())

    # Do NOT write classified CSV here; let the caller decide where to save/append.
    return df, transactions_csv_path


def extract_text(pdf_path):
    """Return the raw extracted text (joined lines) from a PDF using the same logic
    as run_ocr's PDF text extraction step. Useful when callers want the plain OCR text
    rather than parsed transactions."""
    all_lines = []

    doc = fitz.open(pdf_path)
    for page_num in range(len(doc)):
        page = doc[page_num]
        text = page.get_text("text")
        if not text.strip():  # fallback to OCR of page image
            pix = page.get_pixmap()
            img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            text = pytesseract.image_to_string(img)
        for line in text.split("\n"):
            line = line.strip()
            if line:
                all_lines.append(line)

    text_blob = "\n".join(all_lines)
    return text_blob
