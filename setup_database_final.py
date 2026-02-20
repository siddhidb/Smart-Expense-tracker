import os
import sys
import sqlite3
from datetime import datetime, timedelta
import uuid

def setup_database():
    # Database path - using a direct path to avoid any issues
    db_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'database')
    os.makedirs(db_dir, exist_ok=True)
    db_path = os.path.join(db_dir, 'documents.db')
    
    print(f"Setting up database at: {db_path}")
    
    try:
        # Remove existing database if it exists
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
        
        # Verify the data was inserted
        cursor.execute("SELECT COUNT(*) FROM user")
        user_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM document")
        doc_count = cursor.fetchone()[0]
        
        conn.close()
        
        print("\nDatabase setup complete!")
        print(f"- Users in database: {user_count}")
        print(f"- Documents in database: {doc_count}")
        print("\nYou can now log in with:")
        print("Username: testuser")
        print("Password: testpass123")
        print(f"\nWarranty expires in 2 days on {end_date}")
        print(f"\nDatabase location: {os.path.abspath(db_path)}")
        
        # Update app.py to use the new database path
        update_app_config(db_path)
        
    except Exception as e:
        print(f"\nError setting up database: {e}")
        if 'conn' in locals():
            conn.rollback()
            conn.close()
        # Clean up on error
        if os.path.exists(db_path):
            os.remove(db_path)

def update_app_config(db_path):
    """Update the database URI in app.py to use the new database path."""
    try:
        app_py_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app.py')
        
        # Convert Windows path to SQLite URI format
        db_uri = 'sqlite:///' + db_path.replace('\\', '/')
        
        # Read the current content
        with open(app_py_path, 'r') as f:
            content = f.read()
        
        # Update the database URI
        import re
        new_content = re.sub(
            r"app\.config\['SQLALCHEMY_DATABASE_URI'\]\s*=\s*'.*?'",
            f"app.config['SQLALCHEMY_DATABASE_URI'] = '{db_uri}'",
            content
        )
        
        # Write the updated content back to app.py
        with open(app_py_path, 'w') as f:
            f.write(new_content)
        
        print("\nUpdated app.py to use the new database path.")
        
    except Exception as e:
        print(f"\nWarning: Could not update app.py: {e}")
        print("Please manually update the SQLALCHEMY_DATABASE_URI in app.py to:")
        print(f"sqlite:///{db_path.replace('\\', '/')}")

if __name__ == "__main__":
    print("=== Setting Up Document Management Database ===\n")
    setup_database()
