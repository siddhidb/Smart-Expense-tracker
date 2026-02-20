-- Enable foreign key support
PRAGMA foreign_keys = ON;

-- Check current tables
SELECT name FROM sqlite_master WHERE type='table';

-- Check document table structure
PRAGMA table_info(document);

-- Add content_hash column if it doesn't exist
BEGIN TRANSACTION;
CREATE TABLE IF NOT EXISTS document_new (
    id TEXT PRIMARY KEY,
    filename TEXT NOT NULL,
    original_filename TEXT NOT NULL,
    file_extension TEXT NOT NULL,
    file_size INTEGER NOT NULL,
    mime_type TEXT NOT NULL,
    document_type TEXT NOT NULL,
    tags TEXT,
    notes TEXT,
    content_hash TEXT,
    extracted_text TEXT,
    is_encrypted BOOLEAN DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    warranty_start_date DATE,
    warranty_end_date DATE,
    user_id INTEGER NOT NULL,
    FOREIGN KEY (user_id) REFERENCES user (id)
);

-- Copy data from old table to new table
INSERT INTO document_new
SELECT 
    id, filename, original_filename, file_extension, file_size, mime_type,
    document_type, tags, notes, NULL as content_hash, NULL as extracted_text,
    is_encrypted, created_at, updated_at, warranty_start_date, warranty_end_date, user_id
FROM document;

-- Drop old table
DROP TABLE document;

-- Rename new table
ALTER TABLE document_new RENAME TO document;

-- Create indexes
CREATE INDEX IF NOT EXISTS idx_document_user_id ON document(user_id);
CREATE INDEX IF NOT EXISTS idx_document_content_hash ON document(content_hash);

-- Create FTS5 virtual table for full-text search
CREATE VIRTUAL TABLE IF NOT EXISTS document_fts USING fts5(
    id UNINDEXED,
    filename,
    tags,
    notes,
    extracted_text,
    content='document',
    content_rowid='rowid'
);

-- Create triggers for FTS
CREATE TRIGGER IF NOT EXISTS document_ai AFTER INSERT ON document
BEGIN
    INSERT INTO document_fts (rowid, filename, tags, notes, extracted_text)
    VALUES (new.rowid, new.filename, new.tags, new.notes, new.extracted_text);
END;

CREATE TRIGGER IF NOT EXISTS document_ad AFTER DELETE ON document
BEGIN
    INSERT INTO document_fts (document_fts, rowid, filename, tags, notes, extracted_text)
    VALUES ('delete', old.rowid, old.filename, old.tags, old.notes, old.extracted_text);
END;

CREATE TRIGGER IF NOT EXISTS document_au AFTER UPDATE ON document
BEGIN
    INSERT INTO document_fts (document_fts, rowid, filename, tags, notes, extracted_text)
    VALUES ('delete', old.rowid, old.filename, old.tags, old.notes, old.extracted_text);
    
    INSERT INTO document_fts (rowid, filename, tags, notes, extracted_text)
    VALUES (new.rowid, new.filename, new.tags, new.notes, new.extracted_text);
END;

-- Verify the changes
PRAGMA table_info(document);
SELECT name FROM sqlite_master WHERE type='table';

-- Commit changes
COMMIT;
