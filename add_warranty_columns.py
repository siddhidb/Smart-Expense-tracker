from app import app, db
from sqlalchemy import text

def add_warranty_columns():
    with app.app_context():
        # Check if the columns already exist
        conn = db.engine.connect()
        inspector = db.inspect(db.engine)
        columns = [col['name'] for col in inspector.get_columns('document')]
        
        if 'warranty_start_date' not in columns:
            print("Adding warranty_start_date column...")
            conn.execute(text('ALTER TABLE document ADD COLUMN warranty_start_date DATE'))
            
        if 'warranty_end_date' not in columns:
            print("Adding warranty_end_date column...")
            conn.execute(text('ALTER TABLE document ADD COLUMN warranty_end_date DATE'))
            
        conn.close()
        print("Migration completed successfully!")

if __name__ == '__main__':
    add_warranty_columns()
