import sqlite3
import os
from datetime import datetime

def check_warranty_columns():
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
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        print("\nTables in database:", [t[0] for t in tables])
        
        # Check document table schema
        cursor.execute("PRAGMA table_info(document)")
        columns = cursor.fetchall()
        print("\nDocument table columns:")
        for col in columns:
            print(f"  {col[1]} ({col[2]})")
        
        # Check for warranty columns
        warranty_columns = [col for col in columns if 'warranty' in col[1].lower()]
        if not warranty_columns:
            print("\nNo warranty-related columns found in document table!")
        else:
            print("\nWarranty-related columns:")
            for col in warranty_columns:
                print(f"  {col[1]} ({col[2]})")
            
            # Check for data in warranty columns
            cursor.execute("""
                SELECT 
                    id, 
                    original_filename, 
                    document_type,
                    warranty_start_date, 
                    warranty_end_date
                FROM document 
                WHERE warranty_start_date IS NOT NULL 
                   OR warranty_end_date IS NOT NULL
            """)
            
            warranty_docs = cursor.fetchall()
            print(f"\nFound {len(warranty_docs)} documents with warranty dates:")
            
            today = datetime.now().date()
            for doc in warranty_docs:
                doc_id, filename, doc_type, start_date, end_date = doc
                print(f"\nDocument ID: {doc_id}")
                print(f"  Filename: {filename}")
                print(f"  Type: {doc_type}")
                print(f"  Warranty Start: {start_date} (type: {type(start_date)})")
                print(f"  Warranty End: {end_date} (type: {type(end_date)})")
                
                try:
                    if end_date:
                        if isinstance(end_date, str):
                            end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
                        days_remaining = (end_date - today).days
                        status = "Expired" if days_remaining < 0 else f"Active ({days_remaining} days remaining)"
                        print(f"  Status: {status}")
                except Exception as e:
                    print(f"  Error calculating status: {str(e)}")
        
        conn.close()
        
    except Exception as e:
        print(f"Error accessing database: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_warranty_columns()
