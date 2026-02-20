import os
import sys
from datetime import datetime, timedelta

# Add the current directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app, db

# Test database connection and add a test warranty
def test_db_connection():
    with app.app_context():
        try:
            # Test connection
            result = db.session.execute('SELECT 1')
            print("Database connection successful!")
            
            # Check if tables exist
            tables = db.inspect(db.engine).get_table_names()
            print(f"\nTables in database: {tables}")
            
            if 'user' in tables and 'document' in tables:
                print("\nUser and Document tables exist!")
                
                # Count users and documents
                user_count = db.session.execute('SELECT COUNT(*) FROM user').scalar()
                doc_count = db.session.execute('SELECT COUNT(*) FROM document').scalar()
                
                print(f"\nNumber of users: {user_count}")
                print(f"Number of documents: {doc_count}")
                
                # Show warranty documents
                if doc_count > 0:
                    print("\nWarranty documents:")
                    warranties = db.session.execute(
                        'SELECT id, original_filename, warranty_start_date, warranty_end_date FROM document WHERE document_type = "warranty"'
                    ).fetchall()
                    
                    for warranty in warranties:
                        print(f"- {warranty.original_filename} (ID: {warranty.id})")
                        print(f"  Start: {warranty.warranty_start_date}")
                        print(f"  End:   {warranty.warranty_end_date}")
                        
                        if warranty.warranty_end_date:
                            days_remaining = (warranty.warranty_end_date - datetime.now().date()).days
                            print(f"  Days remaining: {days_remaining}")
                            
                            if days_remaining <= 7:
                                print("  STATUS: Expiring soon!")
                            elif days_remaining < 0:
                                print("  STATUS: Expired!")
                            else:
                                print("  STATUS: Active")
                        print()
                        
            else:
                print("\nError: Required tables are missing!")
                
        except Exception as e:
            print(f"Database error: {str(e)}")

if __name__ == '__main__':
    test_db_connection()
