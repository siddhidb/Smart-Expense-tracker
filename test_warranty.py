import os
import sys
from datetime import datetime, timedelta

def check_warranty_info():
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
        import sqlite3
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if document table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='document'")
        if not cursor.fetchone():
            print("Error: 'document' table not found in the database.")
            return
        
        # Get warranty columns
        cursor.execute("PRAGMA table_info(document)")
        columns = [col[1] for col in cursor.fetchall()]
        print("\nDocument table columns:", ", ".join(columns))
        
        # Check for warranty columns
        has_warranty_start = 'warranty_start_date' in columns
        has_warranty_end = 'warranty_end_date' in columns
        
        print(f"\nWarranty columns found:")
        print(f"- warranty_start_date: {'Yes' if has_warranty_start else 'No'}")
        print(f"- warranty_end_date: {'Yes' if has_warranty_end else 'No'}")
        
        if has_warranty_start and has_warranty_end:
            # Count documents with warranty info
            cursor.execute("""
                SELECT COUNT(*) 
                FROM document 
                WHERE warranty_start_date IS NOT NULL 
                OR warranty_end_date IS NOT NULL
            """)
            warranty_count = cursor.fetchone()[0]
            print(f"\nDocuments with warranty info: {warranty_count}")
            
            # Show sample warranty documents
            if warranty_count > 0:
                print("\nSample warranty documents:")
                cursor.execute("""
                    SELECT id, original_filename, warranty_start_date, warranty_end_date 
                    FROM document 
                    WHERE warranty_start_date IS NOT NULL 
                    LIMIT 5
                """)
                for doc in cursor.fetchall():
                    print(f"- ID: {doc[0]}, File: {doc[1]}, Start: {doc[2]}, End: {doc[3]}")
        
        conn.close()
        
    except Exception as e:
        print(f"Error accessing database: {str(e)}")

if __name__ == "__main__":
    check_warranty_info()
