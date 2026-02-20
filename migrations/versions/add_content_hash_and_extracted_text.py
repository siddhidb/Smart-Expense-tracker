"""Add content_hash and extracted_text columns

Revision ID: add_content_hash_to_document
Revises: 
Create Date: 2025-09-08 06:30:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = 'add_content_hash_to_document'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    # Add content_hash column
    op.add_column('document', 
                 sa.Column('content_hash', sa.String(64), nullable=True, index=True))
    
    # Add extracted_text column with full-text search index
    op.add_column('document',
                 sa.Column('extracted_text', sa.Text, nullable=True))
    
    # Create an index on content_hash for faster lookups
    op.create_index('ix_document_content_hash', 'document', ['content_hash'], unique=False)
    
    # Create a full-text search index on extracted_text if using SQLite
    # For SQLite, we'll use FTS5 virtual table
    conn = op.get_bind()
    if conn.dialect.name == 'sqlite':
        conn.execute("""
        CREATE VIRTUAL TABLE IF NOT EXISTS document_fts 
        USING fts5(extracted_text, content='document', content_rowid='id');
        
        -- Create triggers to keep the FTS index up to date
        CREATE TRIGGER document_ai AFTER INSERT ON document
        BEGIN
            INSERT INTO document_fts(rowid, extracted_text) 
            VALUES (new.id, new.extracted_text);
        END;
        
        CREATE TRIGGER document_ad AFTER DELETE ON document
        BEGIN
            INSERT INTO document_fts(document_fts, rowid, extracted_text) 
            VALUES('delete', old.id, old.extracted_text);
        END;
        
        CREATE TRIGGER document_au AFTER UPDATE ON document
        BEGIN
            INSERT INTO document_fts(document_fts, rowid, extracted_text) 
            VALUES('delete', old.id, old.extracted_text);
            INSERT INTO document_fts(rowid, extracted_text) 
            VALUES (new.id, new.extracted_text);
        END;
        
        -- Populate the FTS table with existing data
        INSERT INTO document_fts(rowid, extracted_text)
        SELECT id, extracted_text FROM document;
        """)

def downgrade():
    # Remove the FTS table and triggers if they exist
    conn = op.get_bind()
    if conn.dialect.name == 'sqlite':
        conn.execute("""
        DROP TRIGGER IF EXISTS document_ai;
        DROP TRIGGER IF EXISTS document_ad;
        DROP TRIGGER IF EXISTS document_au;
        DROP TABLE IF EXISTS document_fts;
        """)
    
    # Drop the indexes and columns
    op.drop_index('ix_document_content_hash', 'document')
    op.drop_column('document', 'extracted_text')
    op.drop_column('document', 'content_hash')
