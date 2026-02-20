import os
import sqlite3
from datetime import datetime

def check_warranty_data():
    # Try to find the database file
    db_paths = [
        os.path.join('database', 'documents.db'),
        os.path.join('instance', 'documents.db'),
        'documents.db'
    ]
    
    db_path = None
    for path in db_paths:
        if os.path.exists(path):
            db_path = path
            print(f"Found database at: {os.path.abspath(path)}")
            break
    
    if not db_path:
        print("Error: Could not find database file.")
        return
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if document table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='document'")
        if not cursor.fetchone():
            print("Error: 'document' table not found in the database.")
            return
        
        # Get all documents with warranty dates
        cursor.execute("""
            SELECT id, original_filename, warranty_start_date, warranty_end_date, document_type 
            FROM document 
            WHERE warranty_start_date IS NOT NULL OR warranty_end_date IS NOT NULL
        """)
        
        warranty_docs = cursor.fetchall()
        today = datetime.now().date()
        
        print(f"\nFound {len(warranty_docs)} documents with warranty dates:")
        print("-" * 80)
        
        for doc in warranty_docs:
            doc_id, filename, start_date, end_date, doc_type = doc
            print(f"Document: {filename} (ID: {doc_id}, Type: {doc_type})")
            print(f"  - Start Date: {start_date}")
            print(f"  - End Date: {end_date}")
            
            if end_date:
                if isinstance(end_date, str):
                    end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
                days_left = (end_date - today).days
                status = "Active" if days_left > 30 else "Expiring Soon" if days_left > 0 else "Expired"
                print(f"  - Status: {status} ({abs(days_left)} days {'remaining' if days_left > 0 else 'since expiration'})")
            
            print("-" * 80)
        
        # Print summary
        cursor.execute("SELECT COUNT(*) FROM document WHERE warranty_end_date IS NOT NULL")
        total_with_end_date = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT COUNT(*) 
            FROM document 
            WHERE warranty_end_date IS NOT NULL 
            AND warranty_end_date < date('now')
        """)
        expired_count = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT COUNT(*) 
            FROM document 
            WHERE warranty_end_date IS NOT NULL 
            AND warranty_end_date >= date('now')
            AND warranty_end_date <= date('now', '+30 days')
        """)
        expiring_soon_count = cursor.fetchone()[0]
        
        print("\n=== Warranty Summary ===")
        print(f"Total documents with warranty dates: {len(warranty_docs)}")
        print(f"Documents with end date: {total_with_end_date}")
        print(f"Expired warranties: {expired_count}")
        print(f"Warranties expiring soon (next 30 days): {expiring_soon_count}")
        
        conn.close()
        
    except Exception as e:
        print(f"Error accessing database: {str(e)}")

if __name__ == "__main__":
    check_warranty_data()
