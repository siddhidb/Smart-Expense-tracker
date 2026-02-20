import sqlite3
import os

def check_database_schema():
    db_path = os.path.join('instance', 'documents.db')
    if not os.path.exists(db_path):
        print(f"Error: Database file not found at {db_path}")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Get table info
        cursor.execute("PRAGMA table_info(document)")
        columns = cursor.fetchall()
        
        print("Columns in 'document' table:")
        for col in columns:
            print(f"- {col[1]} ({col[2]})")
        
        # Check for our specific columns
        column_names = [col[1] for col in columns]
        
        if 'content_hash' not in column_names:
            print("\nError: 'content_hash' column is missing")
            return False
            
        if 'extracted_text' not in column_names:
            print("\nError: 'extracted_text' column is missing")
            return False
            
        # Check if the FTS table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='document_fts'")
        if not cursor.fetchone():
            print("\nWarning: 'document_fts' virtual table not found")
            # Not a critical error, just a warning
        
        print("\nDatabase schema check completed successfully!")
        return True
        
    except Exception as e:
        print(f"\nError checking database schema: {str(e)}")
        return False
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    check_database_schema()
