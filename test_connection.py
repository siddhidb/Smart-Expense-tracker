import sqlite3
import os

def test_connection():
    db_path = os.path.join('instance', 'documents.db')
    print(f"Testing connection to: {os.path.abspath(db_path)}")
    
    if not os.path.exists(db_path):
        print("Error: Database file does not exist!")
        return
        
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if tables exist
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        print("\nTables in database:")
        for table in tables:
            print(f"- {table[0]}")
            
            # Show columns for each table
            cursor.execute(f"PRAGMA table_info({table[0]})")
            columns = cursor.fetchall()
            print(f"  Columns: {', '.join([col[1] for col in columns])}")
        
        # Try to read from user table
        try:
            cursor.execute("SELECT * FROM user")
            users = cursor.fetchall()
            print(f"\nFound {len(users)} users in the database")
            for user in users:
                print(f"User: {user}")
        except sqlite3.Error as e:
            print(f"\nError reading from user table: {e}")
            
        # Try to read from document table
        try:
            cursor.execute("SELECT * FROM document")
            docs = cursor.fetchall()
            print(f"\nFound {len(docs)} documents in the database")
            for doc in docs:
                print(f"Document: {doc}")
        except sqlite3.Error as e:
            print(f"\nError reading from document table: {e}")
            
    except sqlite3.Error as e:
        print(f"Database error: {e}")
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == '__main__':
    test_connection()
