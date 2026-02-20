import os
import sqlite3

def test_db_connection():
    # Test file operations first
    test_file = 'test_file.txt'
    try:
        # Test file write
        with open(test_file, 'w') as f:
            f.write('Test content')
        print(f"Successfully wrote to {test_file}")
        
        # Test file read
        with open(test_file, 'r') as f:
            content = f.read()
            print(f"Read from file: {content}")
        
        # Clean up
        os.remove(test_file)
        print(f"Removed {test_file}")
        
        # Test database connection
        db_path = 'test_db.sqlite'
        print(f"\nTesting database connection to {os.path.abspath(db_path)}")
        
        # Remove existing test database if it exists
        if os.path.exists(db_path):
            os.remove(db_path)
        
        # Create and connect to the database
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
        
        # Insert test data
        cursor.execute("INSERT INTO test (name, value) VALUES (?, ?)", ("test1", 123))
        conn.commit()
        
        # Query test data
        cursor.execute("SELECT * FROM test")
        rows = cursor.fetchall()
        print("\nTest data from database:")
        for row in rows:
            print(f"- ID: {row[0]}, Name: {row[1]}, Value: {row[2]}")
        
        # Clean up
        conn.close()
        os.remove(db_path)
        print(f"\nRemoved test database: {db_path}")
        
        print("\nAll tests passed successfully!")
        
    except Exception as e:
        print(f"\nError during test: {e}")
        if 'conn' in locals():
            conn.close()
        if os.path.exists(test_file):
            os.remove(test_file)
        if os.path.exists(db_path):
            os.remove(db_path)

if __name__ == "__main__":
    test_db_connection()
