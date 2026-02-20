import os
import sys
from datetime import datetime, timedelta
import uuid

# Add the current directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app, db
from models import User, Document

def create_test_data():
    with app.app_context():
        # Create necessary directories
        os.makedirs('instance', exist_ok=True)
        os.makedirs('uploads', exist_ok=True)
        
        print("Creating database tables...")
        db.create_all()
        
        # Create test user if it doesn't exist
        user = User.query.filter_by(username='testuser').first()
        if not user:
            print("Creating test user...")
            user = User(
                username='testuser',
                email='test@example.com',
                password_hash=generate_password_hash('testpass123')
            )
            db.session.add(user)
            db.session.commit()
            print("Created test user: testuser / testpass123")
        
        # Add a test warranty
        today = datetime.utcnow().date()
        end_date = today + timedelta(days=2)
        
        print("\nAdding test warranty...")
        print(f"- Expires in: 2 days ({end_date})")
        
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
        
        print("\nTest data added successfully!")
        print("\nYou can now log in with:")
        print("Username: testuser")
        print("Password: testpass123")
        print(f"\nWarranty expires in 2 days on {end_date}")

if __name__ == '__main__':
    try:
        create_test_data()
    except Exception as e:
        print(f"Error creating test data: {str(e)}")
        if 'db' in locals():
            db.session.rollback()
