from app import app, db
from models import User, Document
import os

def init_database():
    with app.app_context():
        # Create all database tables
        print("Creating database tables...")
        db.create_all()
        
        # Add test user if it doesn't exist
        user = User.query.filter_by(username='testuser').first()
        if not user:
            print("Creating test user...")
            user = User(
                username='testuser',
                email='test@example.com',
                password_hash='testpass123'  # In a real app, use set_password()
            )
            db.session.add(user)
            db.session.commit()
            print("Created test user: testuser / testpass123")
        
        print("Database initialization complete!")

if __name__ == "__main__":
    # Ensure instance directory exists
    os.makedirs('instance', exist_ok=True)
    
    # Initialize the database
    init_database()
