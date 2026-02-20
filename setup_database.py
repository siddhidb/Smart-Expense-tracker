import os
import sqlite3
from datetime import datetime, timedelta
import uuid

def create_database():
    # Create instance directory if it doesn't exist
    os.makedirs('instance', exist_ok=True)
    
    # Connect to SQLite database
    db_path = os.path.join('instance', 'documents.db')
    print(f"Creating database at: {os.path.abspath(db_path)}")
    
    try:
        # Remove existing database file if it exists
        if os.path.exists(db_path):
            os.remove(db_path)
            print("Removed existing database file")
        
        # Connect to the database
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Enable foreign key constraints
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
        
        # Create document table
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
        
        # Add test user
        cursor.execute('''
        INSERT INTO user (username, email, password_hash, created_at)
        VALUES (?, ?, ?, ?)
        ''', (
            'testuser',
            'test@example.com',
            'pbkdf2:sha256:260000$...',  # This is just for testing
            datetime.utcnow()
        ))
        
        user_id = cursor.lastrowid
        
        # Add test warranty
        today = datetime.utcnow().date()
        end_date = today + timedelta(days=2)
        
        cursor.execute('''
        INSERT INTO document (
            id, filename, original_filename, file_extension, file_size, mime_type,
            document_type, user_id, warranty_start_date, warranty_end_date, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            str(uuid.uuid4()),
            'test_warranty.pdf',
            'Test Warranty',
            'pdf',
            1024,
            'application/pdf',
            'warranty',
            user_id,
            today,
            end_date,
            datetime.utcnow(),
            datetime.utcnow()
        ))
        
        # Commit changes and close connection
        conn.commit()
        conn.close()
        
        print("\nDatabase created successfully!")
        print("\nYou can now log in with:")
        print("Username: testuser")
        print("Password: testpass123")
        print(f"\nWarranty expires in 2 days on {end_date}")
        
    except Exception as e:
        print(f"\nError creating database: {e}")
        if 'conn' in locals():
            conn.rollback()
            conn.close()

def setup_fts(cursor):
    """Set up full-text search virtual table and triggers."""
    print("Setting up full-text search...")
    
    # Create FTS5 virtual table
    cursor.execute('''
    CREATE VIRTUAL TABLE IF NOT EXISTS document_fts
    USING fts5(
        id UNINDEXED,
        filename,
        tags,
        notes,
        extracted_text,
        content='document',
        content_rowid='rowid'
    )
    ''')
    
    # Create triggers to keep the FTS index up to date
    cursor.execute('''
    CREATE TRIGGER IF NOT EXISTS document_ai AFTER INSERT ON document
    BEGIN
        INSERT INTO document_fts (rowid, filename, tags, notes, extracted_text)
        VALUES (new.rowid, new.filename, new.tags, new.notes, new.extracted_text);
    END;
    ''')
    
    cursor.execute('''
    CREATE TRIGGER IF NOT EXISTS document_ad AFTER DELETE ON document
    BEGIN
        INSERT INTO document_fts (document_fts, rowid, filename, tags, notes, extracted_text)
        VALUES ('delete', old.rowid, old.filename, old.tags, old.notes, old.extracted_text);
    END;
    ''')
    
    cursor.execute('''
    CREATE TRIGGER IF NOT EXISTS document_au AFTER UPDATE ON document
    BEGIN
        INSERT INTO document_fts (document_fts, rowid, filename, tags, notes, extracted_text)
        VALUES ('delete', old.rowid, old.filename, old.tags, old.notes, old.extracted_text);
        
        INSERT INTO document_fts (rowid, filename, tags, notes, extracted_text)
        VALUES (new.rowid, new.filename, new.tags, new.notes, new.extracted_text);
    END;
    ''')
    
    print("Full-text search setup complete!")

def create_test_data(cursor):
    """Create some test data for development."""
    from datetime import datetime, timedelta
    import uuid
    
    print("Creating test data...")
    
    # Create a test user
    cursor.execute('''
    INSERT OR IGNORE INTO user (username, email, password_hash)
    VALUES (?, ?, ?)
    ''', ('testuser', 'test@example.com', 'hashed_password_here'))
    
    # Get the user ID
    user_id = cursor.lastrowid
    
    # Create some test documents
    documents = [
        (str(uuid.uuid4()), 'document1.pdf', 'document1.pdf', 'pdf', 1024, 'application/pdf', 
         'invoice', 'important, finance', 'Quarterly financial report',
         'a1b2c3d4e5f6', 'This is the extracted text from document 1',
         datetime.now() - timedelta(days=30), datetime.now() - timedelta(days=10), user_id),
         
        (str(uuid.uuid4()), 'document2.docx', 'document2.docx', 'docx', 2048, 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
         'contract', 'legal, signed', 'Client contract agreement',
         'b2c3d4e5f6a7', 'This is the extracted text from document 2',
         datetime.now() - timedelta(days=20), datetime.now() - timedelta(days=5), user_id),
         
        (str(uuid.uuid4()), 'document3.jpg', 'document3.jpg', 'jpg', 3072, 'image/jpeg',
         'receipt', 'expense, reimbursement', 'Business lunch receipt',
         'c3d4e5f6a7b8', 'This is the extracted text from document 3',
         datetime.now() - timedelta(days=10), datetime.now(), user_id)
    ]
    
    cursor.executemany('''
    INSERT INTO document (
        id, filename, original_filename, file_extension, file_size, mime_type,
        document_type, tags, notes, content_hash, extracted_text,
        created_at, updated_at, user_id
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', documents)
    
    print(f"Created {len(documents)} test documents for user ID {user_id}")

def main():
    # Create the database and tables
    conn, cursor = create_database()
    
    try:
        # Set up full-text search
        setup_fts(cursor)
        
        # Create test data
        create_test_data(cursor)
        
        # Commit all changes
        conn.commit()
        print("\n✅ Database setup completed successfully!")
        
    except Exception as e:
        print(f"\n❌ Error during database setup: {str(e)}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    main()
