from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import uuid

# Import the db instance from extensions
from extensions import db

class User(UserMixin, db.Model):
    __tablename__ = 'user'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    documents = db.relationship('Document', backref='owner', lazy=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime, nullable=True)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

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
    content_hash = db.Column(db.String(64), nullable=True, comment='SHA-256 hash of file content')
    extracted_text = db.Column(db.Text, nullable=True, comment='Extracted text content for search and comparison')
    
    @property
    def days_to_expiry(self):
        if self.warranty_end_date:
            return (self.warranty_end_date - datetime.utcnow().date()).days
        return None
        
    def update_content_hash(self, file_path):
        """Update the content hash for this document."""
        from file_utils import calculate_file_hash, extract_text_from_image, extract_text_from_pdf
        import filetype
        
        # Calculate file hash
        self.content_hash = calculate_file_hash(file_path)
        
        # Try to extract text for better duplicate detection
        try:
            kind = filetype.guess(file_path)
            if kind is not None:
                if kind.mime.startswith('image/'):
                    self.extracted_text = extract_text_from_image(file_path)
                elif kind.mime == 'application/pdf':
                    self.extracted_text = extract_text_from_pdf(file_path)
        except Exception as e:
            print(f"Error extracting text for content analysis: {e}")
    
    def is_duplicate_of(self, other_doc):
        """Check if this document is a duplicate of another document based on content."""
        if not self.content_hash or not other_doc.content_hash:
            return False
            
        # First check content hash
        if self.content_hash == other_doc.content_hash:
            return True
            
        # If hashes differ but we have extracted text, compare that
        if self.extracted_text and other_doc.extracted_text:
            # Simple text similarity check (can be enhanced with more advanced algorithms)
            import difflib
            similarity = difflib.SequenceMatcher(
                None, 
                self.extracted_text.lower(), 
                other_doc.extracted_text.lower()
            ).ratio()
            
            # Consider documents with >90% text similarity as duplicates
            if similarity > 0.9:
                return True
                
        return False
    
    def to_dict(self):
        return {
            'id': self.id,
            'filename': self.filename,
            'original_filename': self.original_filename,
            'file_extension': self.file_extension,
            'file_size': self.file_size,
            'mime_type': self.mime_type,
            'document_type': self.document_type,
            'tags': self.tags,
            'notes': self.notes,
            'is_encrypted': self.is_encrypted,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'warranty_start_date': self.warranty_start_date.isoformat() if self.warranty_start_date else None,
            'warranty_end_date': self.warranty_end_date.isoformat() if self.warranty_end_date else None,
            'user_id': self.user_id,
            'days_to_expiry': self.days_to_expiry
        }
    
    @staticmethod
    def get_allowed_extensions():
        return {'pdf', 'png', 'jpg', 'jpeg', 'gif', 'doc', 'docx', 'xls', 'xlsx', 'txt'}
    
    @staticmethod
    def get_max_file_size():
        return 16 * 1024 * 1024  # 16MB
