import os
import sqlite3

def apply_sql_fix():
    # Database path
    db_path = os.path.join('instance', 'documents.db')
    sql_script = 'direct_sqlite_fix.sql'
    
    if not os.path.exists(db_path):
        print(f"❌ Error: Database file not found at {os.path.abspath(db_path)}")
        return False
    
    if not os.path.exists(sql_script):
        print(f"❌ Error: SQL script not found at {os.path.abspath(sql_script)}")
        return False
    
    print(f"🔧 Applying SQL fix script to: {os.path.abspath(db_path)}")
    
    try:
        # Connect to the database
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Read the SQL script
        with open(sql_script, 'r') as f:
            sql_commands = f.read()
        
        # Execute the SQL commands
        print("Executing SQL commands...")
        cursor.executescript(sql_commands)
        
        # Commit changes
        conn.commit()
        print("✅ SQL fix applied successfully!")
        
        # Verify the changes
        cursor.execute("PRAGMA table_info(document)")
        columns = [col[1] for col in cursor.fetchall()]
        
        print("\n📋 Document table columns:")
        for col in columns:
            print(f"- {col}")
        
        # Check for our required columns
        required_columns = ['content_hash', 'extracted_text']
        missing_columns = [col for col in required_columns if col not in columns]
        
        if not missing_columns:
            print("\n✅ All required columns are present")
        else:
            print(f"\n❌ Missing columns: {', '.join(missing_columns)}")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error applying SQL fix: {str(e)}")
        if 'conn' in locals():
            conn.rollback()
        return False
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    print("Starting database schema fix...\n")
    if apply_sql_fix():
        print("\n✅ Database fix completed successfully!")
    else:
        print("\n❌ Database fix failed. Please check the error messages above.")
