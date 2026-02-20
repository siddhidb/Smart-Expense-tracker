import os
import sys
from datetime import datetime, timedelta
import uuid

# Add the current directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app, db, User, Document

def setup_test_data():
    with app.app_context():
        try:
            # Create a test user if it doesn't exist
            user = User.query.filter_by(username='testuser').first()
            if not user:
                user = User(
                    username='testuser',
                    email='test@example.com'
                )
                user.set_password('testpass123')
                db.session.add(user)
                db.session.commit()
                print("Created test user: testuser / testpass123")
            
            # Add a test warranty
            today = datetime.utcnow().date()
            end_date = today + timedelta(days=2)
            
            warranty = Document(
                id=str(uuid.uuid4()),
                filename='test_warranty.pdf',
                original_filename='Test Warranty',
                file_extension='pdf',
                file_size=1024,
                mime_type='application/pdf',
                document_type='warranty',
                user_id=user.id,
                warranty_start_date=today,
                warranty_end_date=end_date,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            
            db.session.add(warranty)
            db.session.commit()
            
            print(f"Added test warranty expiring on {end_date}")
            print("\nYou can now log in with:")
            print("Username: testuser")
            print("Password: testpass123")
            
        except Exception as e:
            print(f"Error setting up test data: {str(e)}")
            db.session.rollback()

if __name__ == '__main__':
    setup_test_data()
