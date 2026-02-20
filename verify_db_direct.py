import os
import sqlite3

def verify_database():
    db_path = os.path.join('instance', 'documents.db')
    
    if not os.path.exists(db_path):
        print(f"❌ Error: Database file not found at {os.path.abspath(db_path)}")
        return False
    
    try:
        print(f"🔍 Checking database at: {os.path.abspath(db_path)}")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if tables exist
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        print("\n📋 Tables in database:", ", ".join(tables) if tables else "No tables found!")
        
        # Check document table structure
        if 'document' in tables:
            print("\n📄 Document table structure:")
            cursor.execute("PRAGMA table_info(document)")
            columns = cursor.fetchall()
            
            print(f"Found {len(columns)} columns:")
            for col in columns:
                cid, name, ctype, notnull, dflt_value, pk = col
                print(f"- {name}: {ctype} {'PRIMARY KEY' if pk else ''} {'NOT NULL' if notnull else ''} {f'DEFAULT {dflt_value}' if dflt_value else ''}")
            
            # Check for our required columns
            column_names = [col[1] for col in columns]
            required_columns = ['content_hash', 'extracted_text']
            missing_columns = [col for col in required_columns if col not in column_names]
            
            if missing_columns:
                print(f"\n❌ Missing required columns: {', '.join(missing_columns)}")
                return False
            else:
                print("\n✅ All required columns are present")
        
        # Check if FTS table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='document_fts'")
        if cursor.fetchone():
            print("\n✅ Full-text search (FTS) table exists")
        else:
            print("\n⚠️ Full-text search (FTS) table is missing")
        
        # Check for triggers
        cursor.execute("SELECT name FROM sqlite_master WHERE type='trigger'")
        triggers = [row[0] for row in cursor.fetchall()]
        
        required_triggers = ['document_ai', 'document_ad', 'document_au']
        missing_triggers = [t for t in required_triggers if t not in triggers]
        
        if missing_triggers:
            print(f"\n⚠️ Missing triggers: {', '.join(missing_triggers)}")
        else:
            print("\n✅ All required triggers exist")
        
        # Count documents
        cursor.execute("SELECT COUNT(*) FROM document")
        doc_count = cursor.fetchone()[0]
        print(f"\n📊 Found {doc_count} documents in the database")
        
        if doc_count > 0:
            # Show sample documents
            print("\nSample documents:")
            cursor.execute("SELECT id, original_filename, document_type, content_hash FROM document LIMIT 3")
            for doc in cursor.fetchall():
                doc_id, name, doc_type, content_hash = doc
                print(f"- {name} (Type: {doc_type}, ID: {doc_id})")
                print(f"  Content Hash: {content_hash or 'Not set'}")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error checking database: {str(e)}")
        return False
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    print("🔍 Verifying database schema...\n")
    if verify_database():
        print("\n✅ Database verification completed successfully!")
    else:
        print("\n❌ Database verification found issues. Please check the output above.")
