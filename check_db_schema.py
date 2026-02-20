import sqlite3
import os

def check_db_schema():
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
                    warranty_start_date, 
                    warranty_end_date,
                    document_type
                FROM document 
                WHERE warranty_start_date IS NOT NULL 
                   OR warranty_end_date IS NOT NULL
            """)
            
            warranty_docs = cursor.fetchall()
            print(f"\nFound {len(warranty_docs)} documents with warranty dates:")
            for doc in warranty_docs:
                print(f"\nDocument ID: {doc[0]}")
                print(f"  Filename: {doc[1]}")
                print(f"  Document Type: {doc[4]}")
                print(f"  Warranty Start: {doc[2]}")
                print(f"  Warranty End: {doc[3]}")
                
        conn.close()
        
    except Exception as e:
        print(f"Error accessing database: {str(e)}")

if __name__ == "__main__":
    check_db_schema()
