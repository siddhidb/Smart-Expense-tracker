import re
import pandas as pd
import fitz
import pytesseract
from PIL import Image

pdf_path = "/content/Receipt_May.pdf"   # your PDF file
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# Step 1: Extract raw text lines
all_lines = []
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

# Step 2: Parse transactions
transactions = []
i = 0
while i < len(all_lines):
    line = all_lines[i]

    # Detect date (format: Mar 26, 2025)
    date_match = re.match(r"([A-Za-z]{3}\s+\d{1,2},\s+\d{4})", line)
    if date_match:
        date = date_match.group(1)
        i += 1 # Move to the next line

        # Check for time on the next line
        time = ""
        if i < len(all_lines) and ("AM" in all_lines[i] or "PM" in all_lines[i]):
            time = all_lines[i]
            i += 1 # Move to the next line

        # Check for transaction type on the next line
        txn_type = ""
        if i < len(all_lines) and all_lines[i].upper() in ["CREDIT", "DEBIT"]:
            txn_type = all_lines[i]
            i += 1 # Move to the next line

        # Check for amount line (contains '₹')
        amount = ""
        if i < len(all_lines) and "₹" in all_lines[i]:
            amount_line = all_lines[i]
            amount_match = re.search(r"₹\s*(\d[.,]?\d*)", amount_line)
            if amount_match:
                amount = amount_match.group(1).replace(",", "") # Extract and clean amount
            i += 1 # Move to the next line

        # Try to find merchant name (usually after amount or type, before Transaction ID)
        merchant = "Unknown Merchant" # Default
        while i < len(all_lines) and not "Transaction ID" in all_lines[i]:
             # Look for lines indicating merchant (e.g., "Received from", "Paid to")
            if "Received from" in all_lines[i] or "Paid to" in all_lines[i]:
                merchant = all_lines[i]
                break # Found merchant line
            i += 1 # Move to the next line

        # If we found a potential transaction, add it
        if date and txn_type and amount:
             # Unique ID for transaction
            transaction_id = str(uuid.uuid4())[:8]
            user_id = "U001"  # placeholder

            transactions.append([transaction_id, user_id, date, float(amount), merchant, txn_type])
        # If no transaction found after date, just continue to avoid infinite loop
        else:
            pass # Continue the loop to the next line


    else:
        i += 1 # Move to the next line if no date is matched

# Step 3: Create DataFrame and save
df = pd.DataFrame(transactions, columns=["Transaction_ID", "User_ID","Merchant/Source", "Amount", "Date/Timestamp",  "Type"])
df.to_csv("transactions.csv", index=False)

print("\n✅ Extraction complete. Transactions found:", len(df))
display(df.head())

# Save extracted transactions to CSV
output_file = "transactions.csv"
df.to_csv(output_file, index=False)

print(f"✅ All transactions saved to: {output_file}")
