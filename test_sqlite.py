import os
import sqlite3

def test_sqlite():
    # Create instance directory if it doesn't exist
    os.makedirs('instance', exist_ok=True)
    
    # Database path
    db_path = os.path.join('instance', 'test.db')
    print(f"Testing SQLite at: {os.path.abspath(db_path)}")
    
    try:
        # Remove existing test database if it exists
        if os.path.exists(db_path):
            os.remove(db_path)
        
        # Connect to the database (this will create it)
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Create a test table
        cursor.execute('''
        CREATE TABLE test (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            value INTEGER
        )
        ''')
        
        # Insert some test data
        cursor.execute("INSERT INTO test (name, value) VALUES (?, ?)", ("test1", 123))
        cursor.execute("INSERT INTO test (name, value) VALUES (?, ?)", ("test2", 456))
        
        # Commit changes
        conn.commit()
        
        # Query the data
        cursor.execute("SELECT * FROM test")
        rows = cursor.fetchall()
        
        print("\nTest data from database:")
        for row in rows:
            print(f"- ID: {row[0]}, Name: {row[1]}, Value: {row[2]}")
        
        # Clean up
        conn.close()
        
        # Verify file was created
        if os.path.exists(db_path):
            print(f"\nSuccessfully created database file at: {os.path.abspath(db_path)}")
            print(f"File size: {os.path.getsize(db_path)} bytes")
        else:
            print("\nError: Database file was not created!")
        
    except Exception as e:
        print(f"\nError: {e}")

if __name__ == "__main__":
    test_sqlite()
