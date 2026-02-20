from app import app, db
from models import User, Document

def check_database():
    with app.app_context():
        # Check if tables exist
        from sqlalchemy import inspect
        inspector = inspect(db.engine)
        tables = inspector.get_table_names()
        print("Tables in database:", tables)
        
        if 'user' in tables and 'document' in tables:
            print("\nUser table columns:")
            for column in inspector.get_columns('user'):
                print(f"- {column['name']} ({column['type']})")
            
            print("\nDocument table columns:")
            for column in inspector.get_columns('document'):
                print(f"- {column['name']} ({column['type']})")
            
            # Try to query users
            try:
                users = db.session.execute(db.select(User)).scalars().all()
                print(f"\nFound {len(users)} users:")
                for user in users:
                    print(f"- {user.username} (ID: {user.id})")
            except Exception as e:
                print(f"\nError querying users: {e}")
            
            # Try to query documents
            try:
                docs = db.session.execute(db.select(Document)).scalars().all()
                print(f"\nFound {len(docs)} documents:")
                for doc in docs:
                    print(f"- {doc.original_filename} (Type: {doc.document_type}, ID: {doc.id})")
                    if doc.document_type == 'warranty':
                        print(f"  Warranty: {doc.warranty_start_date} to {doc.warranty_end_date}")
            except Exception as e:
                print(f"\nError querying documents: {e}")
        else:
            print("\nError: Required tables are missing!")

if __name__ == '__main__':
    check_database()
