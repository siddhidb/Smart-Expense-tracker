from app import app, db, Document
from datetime import datetime

def run_migration():
    with app.app_context():
        # Check if the columns already exist to avoid errors
        inspector = db.inspect(db.engine)
        columns = [col['name'] for col in inspector.get_columns('document')]
        
        if 'warranty_start_date' not in columns:
            # Add the new columns
            db.engine.execute('ALTER TABLE document ADD COLUMN warranty_start_date DATE')
            print("Added warranty_start_date column")
        
        if 'warranty_end_date' not in columns:
            db.engine.execute('ALTER TABLE document ADD COLUMN warranty_end_date DATE')
            print("Added warranty_end_date column")
        
        print("Migration completed successfully!")

if __name__ == '__main__':
    run_migration()
