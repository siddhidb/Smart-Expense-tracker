import os
import sqlite3
from datetime import datetime

def check_and_fix_database():
    # Database path
    db_path = os.path.join('instance', 'documents.db')
    
    if not os.path.exists(db_path):
        print(f"❌ Error: Database file not found at {os.path.abspath(db_path)}")
        return False
    
    print(f"🔍 Checking database at: {os.path.abspath(db_path)}")
    
    try:
        # Connect to the database
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Enable foreign keys
        cursor.execute("PRAGMA foreign_keys = ON;")
        
        # Check if document table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='document'")
        if not cursor.fetchone():
            print("❌ Error: 'document' table not found")
            return False
        
        # Get current columns
        cursor.execute("PRAGMA table_info(document)")
        columns = [col[1] for col in cursor.fetchall()]
        print("\n📋 Current columns in 'document' table:", ", ".join(columns) if columns else "No columns found!")
        
        # Check for missing columns
        missing_columns = []
        
        if 'content_hash' not in columns:
            print("\n➕ Adding 'content_hash' column...")
            cursor.execute("ALTER TABLE document ADD COLUMN content_hash TEXT")
            missing_columns.append('content_hash')
        
        if 'extracted_text' not in columns:
            print("\n➕ Adding 'extracted_text' column...")
            cursor.execute("ALTER TABLE document ADD COLUMN extracted_text TEXT")
            missing_columns.append('extracted_text')
        
        # Create FTS table if it doesn't exist
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='document_fts'")
        if not cursor.fetchone():
            print("\n🔧 Creating FTS virtual table...")
            cursor.execute('''
            CREATE VIRTUAL TABLE document_fts USING fts5(
                id UNINDEXED,
                filename,
                tags,
                notes,
                extracted_text,
                content='document',
                content_rowid='rowid'
            )
            ''')
            
            # Create triggers
            print("🔧 Creating triggers for FTS...")
            cursor.execute('''
            CREATE TRIGGER document_ai AFTER INSERT ON document
            BEGIN
                INSERT INTO document_fts (rowid, filename, tags, notes, extracted_text)
                VALUES (new.rowid, new.filename, new.tags, new.notes, new.extracted_text);
            END;
            ''')
            
            cursor.execute('''
            CREATE TRIGGER document_ad AFTER DELETE ON document
            BEGIN
                INSERT INTO document_fts (document_fts, rowid, filename, tags, notes, extracted_text)
                VALUES ('delete', old.rowid, old.filename, old.tags, old.notes, old.extracted_text);
            END;
            ''')
            
            cursor.execute('''
            CREATE TRIGGER document_au AFTER UPDATE ON document
            BEGIN
                INSERT INTO document_fts (document_fts, rowid, filename, tags, notes, extracted_text)
                VALUES ('delete', old.rowid, old.filename, old.tags, old.notes, old.extracted_text);
                
                INSERT INTO document_fts (rowid, filename, tags, notes, extracted_text)
                VALUES (new.rowid, new.filename, new.tags, new.notes, new.extracted_text);
            END;
            ''')
        
        # Commit changes
        conn.commit()
        
        # Verify the changes
        if missing_columns:
            print(f"\n✅ Successfully added columns: {', '.join(missing_columns)}")
        else:
            print("\n✅ All required columns already exist")
        
        # Show current schema
        cursor.execute("PRAGMA table_info(document)")
        print("\n📋 Final document table structure:")
        for col in cursor.fetchall():
            print(f"- {col[1]}: {col[2]}")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        if 'conn' in locals():
            conn.rollback()
        return False
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    print("🔧 Verifying and fixing database schema...\n")
    if check_and_fix_database():
        print("\n✅ Database verification and fix completed successfully!")
    else:
        print("\n❌ Database verification and fix failed. Please check the error messages above.")
