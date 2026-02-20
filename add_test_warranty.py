import os
import sys
from datetime import datetime, timedelta

# Add the current directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app, db
from models import Document, User

def add_test_warranty():
    with app.app_context():
        # Get the first user
        user = User.query.first()
        if not user:
            print("No users found in the database. Please create a user first.")
            return

        # Calculate dates
        today = datetime.utcnow().date()
        end_date = today + timedelta(days=2)
        
        # Create a test warranty
        warranty = Document(
            filename='test_warranty.pdf',
            original_filename='Test Warranty',
            file_extension='pdf',
            file_size=1024,
            mime_type='application/pdf',
            document_type='warranty',
            user_id=user.id,
            warranty_start_date=today,
            warranty_end_date=end_date
        )
        
        try:
            db.session.add(warranty)
            db.session.commit()
            print(f"Added test warranty expiring on {end_date}")
        except Exception as e:
            db.session.rollback()
            print(f"Error adding test warranty: {str(e)}")

if __name__ == '__main__':
    add_test_warranty()
