import os
import sys
from sqlalchemy import create_engine, inspect

# Add the current directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app, db

def check_database():
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'instance/documents.db')
    print(f"Checking database at: {db_path}")
    
    # Check if database file exists
    if not os.path.exists(db_path):
        print("Error: Database file does not exist!")
        return False
    
    try:
        # Create engine and inspect
        engine = create_engine(f'sqlite:///{db_path}')
        inspector = inspect(engine)
        
        # List all tables
        tables = inspector.get_table_names()
        print("\nTables in database:", tables)
        
        # Check if required tables exist
        required_tables = {'user', 'document'}
        missing_tables = required_tables - set(tables)
        
        if missing_tables:
            print(f"\nError: Missing required tables: {', '.join(missing_tables)}")
            return False
        
        # Check columns in user table
        print("\nUser table columns:")
        for column in inspector.get_columns('user'):
            print(f"- {column['name']} ({column['type']})")
        
        # Check columns in document table
        print("\nDocument table columns:")
        for column in inspector.get_columns('document'):
            print(f"- {column['name']} ({column['type']})")
        
        return True
        
    except Exception as e:
        print(f"\nError checking database: {str(e)}")
        return False

def check_data():
    with app.app_context():
        try:
            from models import User, Document
            
            # Check users
            users = User.query.all()
            print(f"\nFound {len(users)} users:")
            for user in users:
                print(f"- {user.username} (ID: {user.id}, Email: {user.email})")
            
            # Check documents
            documents = Document.query.all()
            print(f"\nFound {len(documents)} documents:")
            for doc in documents:
                print(f"- {doc.original_filename} (ID: {doc.id}, Type: {doc.document_type})")
                if doc.document_type == 'warranty':
                    print(f"  Warranty: {doc.warranty_start_date} to {doc.warranty_end_date}")
        
        except Exception as e:
            print(f"\nError checking data: {str(e)}")

if __name__ == '__main__':
    print("=== Database Verification ===")
    if check_database():
        print("\n=== Data Verification ===")
        check_data()
    else:
        print("\nDatabase verification failed. Please check the errors above.")
