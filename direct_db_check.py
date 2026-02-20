import sqlite3
import os

def check_db():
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
        
        # Get table info
        print("\n=== Database Schema ===")
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        for table in tables:
            table_name = table[0]
            print(f"\nTable: {table_name}")
            print("Columns:")
            cursor.execute(f"PRAGMA table_info({table_name})")
            for col in cursor.fetchall():
                print(f"  {col[1]} ({col[2]})")
        
        # Check document table data
        print("\n=== Document Table Data ===")
        cursor.execute("SELECT id, original_filename, document_type, warranty_start_date, warranty_end_date FROM document")
        docs = cursor.fetchall()
        
        print(f"\nFound {len(docs)} documents in the database:")
        for doc in docs:
            doc_id, filename, doc_type, warranty_start, warranty_end = doc
            print(f"\nDocument ID: {doc_id}")
            print(f"  Filename: {filename}")
            print(f"  Type: {doc_type}")
            print(f"  Warranty Start: {warranty_start}")
            print(f"  Warranty End: {warranty_end}")
        
        conn.close()
        
    except Exception as e:
        print(f"Error accessing database: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_db()
