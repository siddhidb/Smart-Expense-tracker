import sqlite3
from datetime import datetime, timedelta
import os

def add_test_warranty():
    # Calculate dates
    today = datetime.now().date()
    end_date = today + timedelta(days=2)
    
    # Connect to the database
    db_path = os.path.join('instance', 'documents.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Get the first user ID
        cursor.execute("SELECT id FROM user LIMIT 1")
        user_id = cursor.fetchone()
        
        if not user_id:
            print("No users found in the database. Please create a user first.")
            return
            
        user_id = user_id[0]
        
        # Add a test warranty
        cursor.execute("""
            INSERT INTO document (
                id, filename, original_filename, file_extension, file_size, 
                mime_type, document_type, user_id, warranty_start_date, warranty_end_date, created_at, updated_at
            ) VALUES (
                ?, 'test_warranty.pdf', 'Test Warranty', 'pdf', 1024, 
                'application/pdf', 'warranty', ?, ?, ?, datetime('now'), datetime('now')
            )
        """, (str(uuid.uuid4()), user_id, today.isoformat(), end_date.isoformat()))
        
        conn.commit()
        print(f"Added test warranty expiring on {end_date}")
        
    except sqlite3.Error as e:
        print(f"Database error: {e}")
    finally:
        conn.close()

if __name__ == '__main__':
    import uuid
    add_test_warranty()
