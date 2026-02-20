import os
import sqlite3

def test_sqlite_connection():
    # Database path
    db_path = os.path.join('instance', 'documents.db')
    
    if not os.path.exists(db_path):
        print(f"❌ Error: Database file not found at {os.path.abspath(db_path)}")
        return False
    
    print(f"🔍 Testing SQLite connection to: {os.path.abspath(db_path)}")
    
    try:
        # Connect to the database
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Test basic query
        cursor.execute("SELECT sqlite_version()")
        version = cursor.fetchone()[0]
        print(f"✅ SQLite version: {version}")
        
        # List all tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        print(f"\n📋 Tables in database: {', '.join(tables) if tables else 'No tables found'}")
        
        # Check document table structure if it exists
        if 'document' in tables:
            cursor.execute("PRAGMA table_info(document)")
            columns = cursor.fetchall()
            
            print("\n📄 Document table structure:")
            for col in columns:
                cid, name, ctype, notnull, dflt_value, pk = col
                print(f"- {name}: {ctype} {'PRIMARY KEY' if pk else ''} {'NOT NULL' if notnull else ''}")
            
            # Check for our required columns
            column_names = [col[1] for col in columns]
            required_columns = ['content_hash', 'extracted_text']
            missing_columns = [col for col in required_columns if col not in column_names]
            
            if missing_columns:
                print(f"\n❌ Missing required columns: {', '.join(missing_columns)}")
            else:
                print("\n✅ All required columns are present")
        
        # Count documents
        cursor.execute("SELECT COUNT(*) FROM document")
        doc_count = cursor.fetchone()[0]
        print(f"\n📊 Found {doc_count} documents in the database")
        
        # Show sample documents if any exist
        if doc_count > 0:
            cursor.execute("SELECT id, original_filename, document_type FROM document LIMIT 3")
            print("\nSample documents:")
            for doc in cursor.fetchall():
                print(f"- {doc[1]} (Type: {doc[2]}, ID: {doc[0]})")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        return False
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    if test_sqlite_connection():
        print("\n✅ Database test completed successfully!")
    else:
        print("\n❌ Database test failed. Please check the error messages above.")
