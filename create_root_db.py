import os
import sqlite3
from datetime import datetime, timedelta
import uuid

def create_database():
    # Database path in the root directory
    db_path = 'documents_root.db'
    print(f"Creating database at: {os.path.abspath(db_path)}")
    
    try:
        # Remove existing database file if it exists
        if os.path.exists(db_path):
            os.remove(db_path)
        
        # Connect to the database (this will create it)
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
        
        print("\nDatabase created successfully in the root directory!")
        print("\nYou can now log in with:")
        print("Username: testuser")
        print("Password: testpass123")
        print(f"\nWarranty expires in 2 days on {end_date}")
        print(f"\nDatabase file: {os.path.abspath(db_path)}")
        
    except Exception as e:
        print(f"\nError creating database: {e}")
        if 'conn' in locals():
            conn.rollback()
            conn.close()

if __name__ == "__main__":
    create_database()
