import sqlite3
import os

def update_database():
    db_path = os.path.join('instance', 'documents.db')
    
    if not os.path.exists(db_path):
        print(f"Error: Database file not found at {db_path}")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if the columns already exist
        cursor.execute("PRAGMA table_info(document)")
        columns = [col[1] for col in cursor.fetchall()]
        
        # Add content_hash column if it doesn't exist
        if 'content_hash' not in columns:
            print("Adding 'content_hash' column...")
            cursor.execute("""
                ALTER TABLE document 
                ADD COLUMN content_hash TEXT
            """)
        
        # Add extracted_text column if it doesn't exist
        if 'extracted_text' not in columns:
            print("Adding 'extracted_text' column...")
            cursor.execute("""
                ALTER TABLE document 
                ADD COLUMN extracted_text TEXT
            """)
        
        # Commit the changes
        conn.commit()
        print("Database schema updated successfully!")
        return True
        
    except Exception as e:
        print(f"Error updating database: {str(e)}")
        return False
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    update_database()
