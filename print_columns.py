import sqlite3

con = sqlite3.connect('database/documents.db')
cur = con.cursor()
cur.execute('PRAGMA table_info(document)')
cols = [c[1] for c in cur.fetchall()]
print('Columns in document table:')
for c in cols:
	print(f'- {c}')
print(f"\nHas content_hash: {'content_hash' in cols}")
print(f"Has extracted_text: {'extracted_text' in cols}")
con.close() 