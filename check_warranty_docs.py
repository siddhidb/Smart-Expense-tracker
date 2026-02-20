from app import app, db
from models import Document
from datetime import datetime, timedelta

def check_warranty_docs():
    with app.app_context():
        # Get all documents with warranty dates
        warranty_docs = Document.query.filter(
            Document.warranty_end_date.isnot(None)
        ).all()
        
        print(f"Found {len(warranty_docs)} documents with warranty dates")
        print("-" * 80)
        
        today = datetime.utcnow().date()
        
        for doc in warranty_docs:
            print(f"Document: {doc.original_filename} (ID: {doc.id})")
            print(f"  - Type: {doc.document_type}")
            print(f"  - Warranty Start: {doc.warranty_start_date}")
            print(f"  - Warranty End: {doc.warranty_end_date}")
            
            if doc.warranty_end_date:
                if isinstance(doc.warranty_end_date, str):
                    end_date = datetime.strptime(doc.warranty_end_date, '%Y-%m-%d').date()
                else:
                    end_date = doc.warranty_end_date
                
                days_remaining = (end_date - today).days
                status = "Expired" if days_remaining < 0 else f"Active ({days_remaining} days remaining)"
                print(f"  - Status: {status}")
            
            print("-" * 80)

if __name__ == "__main__":
    check_warranty_docs()
