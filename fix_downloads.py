import os
import sys
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import uuid

# Create a minimal Flask app for this script
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.abspath(os.path.join(os.path.dirname(__file__), 'database/documents.db'))
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'uploads'

db = SQLAlchemy(app)

# Define the Document model
class Document(db.Model):
    __tablename__ = 'document'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    filename = db.Column(db.String(255), nullable=False)
    original_filename = db.Column(db.String(255), nullable=False)
    file_extension = db.Column(db.String(10), nullable=False)
    file_size = db.Column(db.Integer, nullable=False)
    mime_type = db.Column(db.String(100), nullable=False)
    document_type = db.Column(db.String(50), nullable=False)
    tags = db.Column(db.String(255))
    notes = db.Column(db.Text)
    is_encrypted = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    warranty_start_date = db.Column(db.Date, nullable=True)
    warranty_end_date = db.Column(db.Date, nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

def check_documents():
    with app.app_context():
        # Get all documents from the database
        documents = Document.query.all()
        print(f"Found {len(documents)} documents in the database:")
        
        upload_folder = os.path.abspath(os.path.join(os.path.dirname(__file__), app.config['UPLOAD_FOLDER']))
        print(f"\nUpload folder: {upload_folder}")
        
        # List files in upload directory
        try:
            files = os.listdir(upload_folder)
            print(f"\nFiles in upload folder ({len(files)}):")
            for f in files:
                print(f"  - {f}")
        except Exception as e:
            print(f"Error listing upload folder: {str(e)}")
        
        # Check each document
        print("\nDocument details:")
        for doc in documents:
            file_path = os.path.join(upload_folder, doc.filename)
            exists = os.path.exists(file_path)
            print(f"\nDocument ID: {doc.id}")
            print(f"Original filename: {doc.original_filename}")
            print(f"Stored filename: {doc.filename}")
            print(f"File exists: {exists}")
            print(f"Full path: {file_path}")
            if not exists:
                print("ERROR: File not found!")
                # Try to find a matching file by original filename
                for f in os.listdir(upload_folder):
                    if doc.original_filename.lower() in f.lower():
                        print(f"  - Possible match found: {f}")
                        print(f"  - You might want to update the filename in the database with:")
                        print(f"    UPDATE document SET filename = '{f}' WHERE id = '{doc.id}';")

if __name__ == "__main__":
    check_documents()
