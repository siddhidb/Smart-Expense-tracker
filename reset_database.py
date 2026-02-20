import os
import sqlite3
from datetime import datetime, timedelta
import uuid

def delete_database():
    """Remove the existing database file if it exists."""
    db_path = os.path.join('instance', 'documents.db')
    if os.path.exists(db_path):
        try:
            os.remove(db_path)
            print(f"✅ Deleted existing database at {os.path.abspath(db_path)}")
            return True
        except Exception as e:
            print(f"❌ Error deleting database: {e}")
            return False
    else:
        print("ℹ️ No existing database found to delete")
        return True

def create_database():
    """Create a new database with the correct schema."""
    # Ensure instance directory exists
    os.makedirs('instance', exist_ok=True)
    db_path = os.path.join('instance', 'documents.db')
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Enable foreign keys
        cursor.execute("PRAGMA foreign_keys = ON;")
        
        # Create user table
        cursor.execute('''
        CREATE TABLE user (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_login TIMESTAMP
        )
        ''')
        
        # Create document table with all required fields
        cursor.execute('''
        CREATE TABLE document (
            id TEXT PRIMARY KEY,
            filename TEXT NOT NULL,
            original_filename TEXT NOT NULL,
            file_extension TEXT NOT NULL,
            file_size INTEGER NOT NULL,
            mime_type TEXT NOT NULL,
            document_type TEXT NOT NULL,
            tags TEXT,
            notes TEXT,
            content_hash TEXT,
            extracted_text TEXT,
            is_encrypted BOOLEAN DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            warranty_start_date DATE,
            warranty_end_date DATE,
            user_id INTEGER NOT NULL,
            FOREIGN KEY (user_id) REFERENCES user (id)
        )
        ''')
        
        # Create FTS5 virtual table for full-text search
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
        
        # Create triggers for FTS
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
        
        # Create test user
        cursor.execute('''
        INSERT INTO user (username, email, password_hash)
        VALUES (?, ?, ?)
        ''', ('testuser', 'test@example.com', 'pbkdf2:sha256:260000$example$1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef'))
        
        user_id = cursor.lastrowid
        
        # Create test documents
        test_docs = [
            (str(uuid.uuid4()), 'doc1.pdf', 'document1.pdf', 'pdf', 1024, 'application/pdf', 
             'invoice', 'important', 'Test document 1',
             'a1b2c3d4e5f6', 'This is the extracted text from document 1',
             datetime.now() - timedelta(days=30), datetime.now() - timedelta(days=10), user_id),
             
            (str(uuid.uuid4()), 'doc2.docx', 'document2.docx', 'docx', 2048, 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
             'contract', 'legal', 'Test document 2',
             'b2c3d4e5f6a7', 'This is the extracted text from document 2',
             datetime.now() - timedelta(days=20), datetime.now() - timedelta(days=5), user_id)
        ]
        
        cursor.executemany('''
        INSERT INTO document (
            id, filename, original_filename, file_extension, file_size, mime_type,
            document_type, tags, notes, content_hash, extracted_text,
            created_at, updated_at, user_id
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', test_docs)
        
        conn.commit()
        print("✅ Database created successfully with test data")
        print(f"   - Test user: testuser / testpass123")
        print(f"   - Database location: {os.path.abspath(db_path)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error creating database: {e}")
        if 'conn' in locals():
            conn.rollback()
        return False
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    print("🔄 Resetting database...")
    if delete_database() and create_database():
        print("\n✅ Database reset completed successfully!")
        print("\nVerifying database structure...")
        import verify_db_direct
        verify_db_direct.verify_database()
    else:
        print("\n❌ Database reset failed. Please check the error messages above.")
