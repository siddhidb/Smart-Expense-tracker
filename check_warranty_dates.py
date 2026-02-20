import sqlite3
from datetime import datetime

def check_warranty_dates():
    # Connect to the database
    conn = sqlite3.connect('database/documents.db')
    cursor = conn.cursor()
    
    # Get all documents with warranty dates
    cursor.execute("""
        SELECT id, original_filename, warranty_start_date, warranty_end_date 
        FROM document 
        WHERE warranty_start_date IS NOT NULL OR warranty_end_date IS NOT NULL
    """)
    
    warranty_docs = cursor.fetchall()
    today = datetime.now().date()
    
    print(f"Found {len(warranty_docs)} documents with warranty information:")
    
    # Print details for each document
    for doc in warranty_docs:
        doc_id, filename, start_date, end_date = doc
        print(f"\nDocument: {filename} (ID: {doc_id})")
        print(f"Warranty Start: {start_date}")
        print(f"Warranty End: {end_date}")
        
        if end_date:
            end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
            days_left = (end_date - today).days
            status = "Active" if days_left > 30 else "Expiring Soon" if days_left > 0 else "Expired"
            print(f"Status: {status} ({abs(days_left)} days {'remaining' if days_left > 0 else 'since expiration'})")
    
    # Print summary
    active = sum(1 for d in warranty_docs 
                if d[3] and (datetime.strptime(d[3], '%Y-%m-%d').date() - today).days > 30)
    expiring = sum(1 for d in warranty_docs 
                  if d[3] and 0 <= (datetime.strptime(d[3], '%Y-%m-%d').date() - today).days <= 30)
    expired = sum(1 for d in warranty_docs 
                 if d[3] and (datetime.strptime(d[3], '%Y-%m-%d').date() - today).days < 0)
    
    print("\n=== Warranty Summary ===")
    print(f"Total Warranties: {len(warranty_docs)}")
    print(f"Active: {active}")
    print(f"Expiring Soon: {expiring}")
    print(f"Expired: {expired}")
    
    conn.close()

if __name__ == "__main__":
    check_warranty_dates()
