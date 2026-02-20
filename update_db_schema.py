import os
import sys
from sqlalchemy import text

# Add the current directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app, db

def update_database_schema():
    with app.app_context():
        # Get the database engine
        engine = db.engine
        
        # Check if content_hash column exists
        try:
            with engine.connect() as conn:
                # Check if content_hash column exists
                result = conn.execute(text("PRAGMA table_info(document)"))
                columns = [row[1] for row in result]
                
                print("Current columns in document table:", columns)
                
                # Add content_hash column if it doesn't exist
                if 'content_hash' not in columns:
                    print("Adding content_hash column...")
                    conn.execute(text("ALTER TABLE document ADD COLUMN content_hash VARCHAR(64)"))
                    conn.commit()
                    print("Added content_hash column")
                
                # Add extracted_text column if it doesn't exist
                if 'extracted_text' not in columns:
                    print("Adding extracted_text column...")
                    conn.execute(text("ALTER TABLE document ADD COLUMN extracted_text TEXT"))
                    conn.commit()
                    print("Added extracted_text column")
                
                # Create index on content_hash if it doesn't exist
                print("Ensuring index on content_hash...")
                conn.execute(text("""
                    CREATE INDEX IF NOT EXISTS ix_document_content_hash 
                    ON document (content_hash)
                
                
                """))
                
                # Create FTS5 virtual table for full-text search
                print("Setting up full-text search...")
                conn.execute(text("""
                    CREATE VIRTUAL TABLE IF NOT EXISTS document_fts 
                    USING fts5(extracted_text, content='document', content_rowid='id')
                
                
                """))
                
                # Create triggers to keep the FTS index up to date
                print("Creating triggers...")
                conn.execute(text("""
                    CREATE TRIGGER IF NOT EXISTS document_ai AFTER INSERT ON document
                    BEGIN
                        INSERT INTO document_fts(rowid, extracted_text) 
                        VALUES (new.id, new.extracted_text);
                    END;
                """))
                
                conn.execute(text("""
                    CREATE TRIGGER IF NOT EXISTS document_ad AFTER DELETE ON document
                    BEGIN
                        INSERT INTO document_fts(document_fts, rowid, extracted_text) 
                        VALUES('delete', old.id, old.extracted_text);
                    END;
                """))
                
                conn.execute(text("""
                    CREATE TRIGGER IF NOT EXISTS document_au AFTER UPDATE ON document
                    BEGIN
                        INSERT INTO document_fts(document_fts, rowid, extracted_text) 
                        VALUES('delete', old.id, old.extracted_text);
                        INSERT INTO document_fts(rowid, extracted_text) 
                        VALUES (new.id, new.extracted_text);
                    END;
                """))
                
                print("Database schema updated successfully!")
                
        except Exception as e:
            print(f"Error updating database schema: {str(e)}")
            return False
        
        return True

if __name__ == '__main__':
    print("Updating database schema...")
    if update_database_schema():
        print("Database schema update completed successfully!")
    else:
        print("Failed to update database schema.")
