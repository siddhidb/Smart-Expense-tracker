import os
import sqlite3

def check_database_schema():
    # Database path
    db_path = os.path.join('instance', 'documents.db')
    
    if not os.path.exists(db_path):
        print(f"❌ Error: Database file not found at {os.path.abspath(db_path)}")
        return False
    
    print(f"🔍 Checking database at: {os.path.abspath(db_path)}")
    
    try:
        # Connect to the database with isolation_level=None for auto-commit
        conn = sqlite3.connect(db_path, isolation_level=None)
        cursor = conn.cursor()
        
        # Enable foreign keys
        cursor.execute("PRAGMA foreign_keys = ON;")
        
        # Get list of tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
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
        
        # Check if FTS table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='document_fts'")
        if cursor.fetchone():
            print("\n✅ Full-text search (FTS) table exists")
            
            # Check triggers
            cursor.execute("SELECT name FROM sqlite_master WHERE type='trigger'")
            triggers = [row[0] for row in cursor.fetchall()]
            
            required_triggers = ['document_ai', 'document_ad', 'document_au']
            missing_triggers = [t for t in required_triggers if t not in triggers]
            
            if missing_triggers:
                print(f"❌ Missing triggers: {', '.join(missing_triggers)}")
            else:
                print("✅ All required triggers exist")
        else:
            print("\n❌ Full-text search (FTS) table is missing")
        
        # Count documents
        cursor.execute("SELECT COUNT(*) FROM document")
        doc_count = cursor.fetchone()[0]
        print(f"\n📊 Found {doc_count} documents in the database")
        
        if doc_count > 0:
            # Show sample documents
            print("\nSample documents:")
            cursor.execute("""
                SELECT id, original_filename, document_type, 
                       content_hash IS NOT NULL as has_hash, 
                       extracted_text IS NOT NULL as has_text
                FROM document 
                LIMIT 3
            """)
            
            for doc in cursor.fetchall():
                doc_id, name, doc_type, has_hash, has_text = doc
                print(f"- {name} (Type: {doc_type}, ID: {doc_id})")
                print(f"  Content Hash: {'✅' if has_hash else '❌'}, Extracted Text: {'✅' if has_text else '❌'}")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error checking database: {str(e)}")
        return False
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    print("🔍 Verifying database schema...\n")
    if check_database_schema():
        print("\n✅ Database verification completed!")
    else:
        print("\n❌ Database verification found issues. Please check the output above.")
