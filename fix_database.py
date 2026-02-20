import os
import sys
from datetime import datetime

# Add the current directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def add_warranty_columns():
    try:
        # Import necessary modules
        from sqlalchemy import create_engine, text
        from sqlalchemy.orm import sessionmaker
        
        # Database path
        db_path = os.path.join(os.path.dirname(__file__), 'instance', 'documents.db')
        db_uri = f'sqlite:///{db_path}'
        
        # Create SQLAlchemy engine
        engine = create_engine(db_uri)
        
        # Create a session
        Session = sessionmaker(bind=engine)
        session = Session()
        
        # Check if the columns already exist
        inspector = engine.dialect.get_columns(engine, 'document')
        columns = [col['name'] for col in inspector]
        
        # Add columns if they don't exist
        if 'warranty_start_date' not in columns:
            print("Adding warranty_start_date column...")
            session.execute(text('ALTER TABLE document ADD COLUMN warranty_start_date DATE'))
            
        if 'warranty_end_date' not in columns:
            print("Adding warranty_end_date column...")
            session.execute(text('ALTER TABLE document ADD COLUMN warranty_end_date DATE'))
        
        # Commit changes
        session.commit()
        print("Database schema updated successfully!")
        
    except Exception as e:
        print(f"Error: {str(e)}")
        if 'session' in locals():
            session.rollback()
    finally:
        if 'session' in locals():
            session.close()

if __name__ == '__main__':
    print("Starting database migration...")
    add_warranty_columns()
    print("Migration completed.")
