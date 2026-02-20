import pandas as pd
from ocr_final import parse_text_to_transactions


def test_parse_text_to_transactions_simple():
    sample = '''
01/05/2025
12:34 PM
DEBIT
$1,234.56
Some Store

Jan 6, 2025
CREDIT
₹2000
Another Merchant
'''
    df = parse_text_to_transactions(sample, user_id='TST')
    # Expect two transactions with correct columns
    assert isinstance(df, pd.DataFrame)
    assert list(df.columns) == ["Transaction_ID", "User_ID", "Merchant/Source", "Amount", "Date/Timestamp", "Type"]
    assert len(df) == 2
    assert df.iloc[0]["User_ID"] == 'TST'
    assert df.iloc[0]["Merchant/Source"] in ("Some Store", "Another Merchant")
