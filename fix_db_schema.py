import sqlite3
import os


def fix_database():
    # Path to the database used by the Flask app
    db_path = os.path.join('database', 'documents.db')

    # Create a backup
    backup_path = os.path.join('database', 'documents_backup.db')
    with open(db_path, 'rb') as src, open(backup_path, 'wb') as dst:
        dst.write(src.read())
    print(f"Created backup at {backup_path}")

    # Connect to the database
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    try:
        # Enable foreign key constraints
        cursor.execute("PRAGMA foreign_keys = ON")

        # Check current columns
        cursor.execute("PRAGMA table_info(document)")
        columns = [column[1] for column in cursor.fetchall()]

        # Add warranty columns if they don't exist
        if 'warranty_start_date' not in columns:
            print("Adding warranty_start_date column...")
            cursor.execute("ALTER TABLE document ADD COLUMN warranty_start_date DATE")

        if 'warranty_end_date' not in columns:
            print("Adding warranty_end_date column...")
            cursor.execute("ALTER TABLE document ADD COLUMN warranty_end_date DATE")

        # Add content_hash if missing
        if 'content_hash' not in columns:
            print("Adding content_hash column and index...")
            cursor.execute("ALTER TABLE document ADD COLUMN content_hash TEXT")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_document_content_hash ON document(content_hash)")

        # Add extracted_text if missing
        if 'extracted_text' not in columns:
            print("Adding extracted_text column...")
            cursor.execute("ALTER TABLE document ADD COLUMN extracted_text TEXT")

        # Commit changes
        conn.commit()
        print("Database schema updated successfully!")

        # Show resulting columns
        cursor.execute("PRAGMA table_info(document)")
        updated_columns = [column[1] for column in cursor.fetchall()]
        print("Updated document table columns:")
        for col in updated_columns:
            print(f"- {col}")

    except Exception as e:
        print(f"Error: {str(e)}")
        conn.rollback()
    finally:
        conn.close()


if __name__ == "__main__":
    print("Starting database schema update...")
    fix_database()
    print("Process completed.")
