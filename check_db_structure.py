import sqlite3
import os

def check_database_structure():
    # Check which database file exists
    db_paths = [
        'database/documents.db',
        'instance/documents.db',
        'documents.db'
    ]
    
    db_path = None
    for path in db_paths:
        if os.path.exists(path):
            db_path = path
            print(f"Found database at: {os.path.abspath(path)}")
            break
    
    if not db_path:
        print("No database file found in common locations.")
        return
    
    # Connect to the database
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Get list of tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    
    print("\nTables in database:")
    for table in tables:
        print(f"- {table[0]}")
    
    # Check document table structure
    if 'document' in [t[0] for t in tables]:
        print("\nDocument table structure:")
        cursor.execute("PRAGMA table_info(document)")
        columns = cursor.fetchall()
        for col in columns:
            print(f"- {col[1]} ({col[2]})")
        
        # Count documents
        cursor.execute("SELECT COUNT(*) FROM document")
        count = cursor.fetchone()[0]
        print(f"\nTotal documents: {count}")
        
        # Check documents with warranty info
        cursor.execute("SELECT COUNT(*) FROM document WHERE warranty_start_date IS NOT NULL OR warranty_end_date IS NOT NULL")
        warranty_count = cursor.fetchone()[0]
        print(f"Documents with warranty info: {warranty_count}")
        
        # Show sample warranty documents
        if warranty_count > 0:
            print("\nSample warranty documents:")
            cursor.execute("SELECT id, original_filename, warranty_start_date, warranty_end_date FROM document WHERE warranty_start_date IS NOT NULL LIMIT 5")
            for doc in cursor.fetchall():
                print(f"- ID: {doc[0]}, File: {doc[1]}, Start: {doc[2]}, End: {doc[3]}")
    
    conn.close()

if __name__ == "__main__":
    check_database_structure()
