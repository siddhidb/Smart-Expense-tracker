import os
import sys
from app import app, db
from models import Document

def check_documents():
    with app.app_context():
        # Get all documents from the database
        documents = Document.query.all()
        print(f"Found {len(documents)} documents in the database:")
        
        upload_folder = os.path.abspath(os.path.join(app.root_path, app.config['UPLOAD_FOLDER']))
        print(f"\nUpload folder: {upload_folder}")
        
        # List files in upload directory
        try:
            files = os.listdir(upload_folder)
            print(f"\nFiles in upload folder ({len(files)}): {files}")
        except Exception as e:
            print(f"Error listing upload folder: {str(e)}")
        
        # Check each document
        for doc in documents:
            file_path = os.path.join(upload_folder, doc.filename)
            exists = os.path.exists(file_path)
            print(f"\nDocument ID: {doc.id}")
            print(f"Original filename: {doc.original_filename}")
            print(f"Stored filename: {doc.filename}")
            print(f"File exists: {exists}")
            print(f"Full path: {file_path}")

if __name__ == "__main__":
    check_documents()
