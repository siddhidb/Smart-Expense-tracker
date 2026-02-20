import sqlite3
import os

def verify_database():
    db_path = os.path.join('instance', 'documents.db')
    
    if not os.path.exists(db_path):
        print(f"Error: Database file not found at {db_path}")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Get table info
        cursor.execute("PRAGMA table_info(document)")
        columns = cursor.fetchall()
        
        print("\nColumns in 'document' table:")
        column_names = [col[1] for col in columns]
        for col in columns:
            print(f"- {col[1]} ({col[2]})")
        
        # Check for our specific columns
        success = True
        if 'content_hash' not in column_names:
            print("\n❌ Error: 'content_hash' column is missing")
            success = False
        else:
            print("\n✅ 'content_hash' column exists")
            
        if 'extracted_text' not in column_names:
            print("❌ Error: 'extracted_text' column is missing")
            success = False
        else:
            print("✅ 'extracted_text' column exists")
        
        return success
        
    except Exception as e:
        print(f"\n❌ Error checking database: {str(e)}")
        return False
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    print("Verifying database schema...")
    if verify_database():
        print("\n✅ Database verification completed successfully!")
    else:
        print("\n❌ Database verification found issues. Please check the output above.")
