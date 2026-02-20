import os
import sqlite3
from datetime import datetime, timedelta
import uuid

def create_tables(conn):
    cursor = conn.cursor()
    
    # Create user table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS user (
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
    CREATE TABLE IF NOT EXISTS document (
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
    
    conn.commit()
    print("Created database tables")

def add_test_data(conn):
    cursor = conn.cursor()
    
    # Add test user
    cursor.execute("SELECT id FROM user WHERE username = 'testuser'")
    user = cursor.fetchone()
    
    if not user:
        cursor.execute('''
        INSERT INTO user (username, email, password_hash, created_at)
        VALUES (?, ?, ?, ?)
        ''', ('testuser', 'test@example.com', 'pbkdf2:sha256:260000$...', datetime.utcnow()))
        
        user_id = cursor.lastrowid
        print(f"Added test user with ID: {user_id}")
    else:
        user_id = user[0]
        print(f"Test user already exists with ID: {user_id}")
    
    # Add test warranty
    today = datetime.utcnow().date()
    end_date = today + timedelta(days=2)
    
    cursor.execute('''
    INSERT OR IGNORE INTO document (
        id, filename, original_filename, file_extension, file_size, mime_type,
        document_type, user_id, warranty_start_date, warranty_end_date, created_at, updated_at
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        str(uuid.uuid4()), 'test_warranty.pdf', 'Test Warranty', 'pdf', 1024,
        'application/pdf', 'warranty', user_id, today, end_date,
        datetime.utcnow(), datetime.utcnow()
    ))
    
    conn.commit()
    print(f"Added test warranty expiring on {end_date}")

def main():
    # Create instance directory if it doesn't exist
    os.makedirs('instance', exist_ok=True)
    
    # Connect to SQLite database
    db_path = os.path.join('instance', 'documents.db')
    conn = sqlite3.connect(db_path)
    
    try:
        # Enable foreign key constraints
        conn.execute("PRAGMA foreign_keys = ON")
        
        # Create tables if they don't exist
        create_tables(conn)
        
        # Add test data
        add_test_data(conn)
        
        print("\nDatabase setup complete!")
        print("You can now log in with:")
        print("Username: testuser")
        print("Password: testpass123")
        
    except sqlite3.Error as e:
        print(f"Database error: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    main()
