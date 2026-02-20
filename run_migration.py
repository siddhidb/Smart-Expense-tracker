from flask_migrate import Migrate, upgrade
from app import app, db

def run_migrations():
    with app.app_context():
        # This will run all pending migrations
        upgrade()
        print("Database migration completed successfully!")

if __name__ == '__main__':
    run_migrations()
