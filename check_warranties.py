from datetime import datetime
from app import create_app, db
from models import Document

app = create_app()

def check_warranty_documents():
    with app.app_context():
        today = datetime.utcnow().date()
        print("\n=== Warranty Document Report ===")
        
        # Get all documents with warranty information
        warranty_docs = Document.query.filter(
            Document.warranty_start_date.isnot(None) | 
            Document.warranty_end_date.isnot(None)
        ).all()
        
        print(f"\nFound {len(warranty_docs)} documents with warranty information:")
        
        for doc in warranty_docs:
            print(f"\nDocument ID: {doc.id}")
            print(f"Title: {doc.original_filename}")
            print(f"Warranty Start: {doc.warranty_start_date}")
            print(f"Warranty End: {doc.warranty_end_date}")
            
            if doc.warranty_end_date:
                days_left = (doc.warranty_end_date - today).days
                status = "Active" if days_left > 30 else "Expiring Soon" if days_left > 0 else "Expired"
                print(f"Status: {status} ({days_left} days {'remaining' if days_left > 0 else 'since expiration'})")
            else:
                print("Status: No end date specified")
        
        # Print summary
        active = sum(1 for d in warranty_docs 
                    if d.warranty_end_date and (d.warranty_end_date - today).days > 30)
        expiring = sum(1 for d in warranty_docs 
                      if d.warranty_end_date and 0 <= (d.warranty_end_date - today).days <= 30)
        expired = sum(1 for d in warranty_docs 
                     if d.warranty_end_date and (d.warranty_end_date - today).days < 0)
        
        print("\n=== Warranty Summary ===")
        print(f"Total Warranties: {len(warranty_docs)}")
        print(f"Active: {active}")
        print(f"Expiring Soon: {expiring}")
        print(f"Expired: {expired}")

if __name__ == "__main__":
    check_warranty_documents()
