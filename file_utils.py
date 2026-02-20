import os
import hashlib
import filetype
from PIL import Image
import pytesseract
import os
import shutil
from pdf2image import convert_from_bytes
import io

# Tesseract configuration helpers
def get_tesseract_cmd():
    """Return a valid tesseract executable path or None.

    Order of checks:
    - TESSERACT_CMD environment variable
    - Common Windows install locations
    - system PATH via shutil.which
    """
    # 1) environment variable
    env = os.environ.get('TESSERACT_CMD') or os.environ.get('TESSERACT_PATH')
    if env:
        if os.path.isfile(env):
            return env
        # allow pointing to folder
        exe = os.path.join(env, 'tesseract.exe')
        if os.path.isfile(exe):
            return exe

    # 2) common Windows install locations
    common = [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Tesseract-OCR\tesseract.exe",
    ]
    for p in common:
        if os.path.isfile(p):
            return p

    # 3) check PATH
    which = shutil.which('tesseract')
    if which:
        return which

    return None


# Module-level flag indicating whether Tesseract was found/configured
TESSERACT_AVAILABLE = False

def configure_tesseract():
    """Try to configure pytesseract to point at a valid tesseract executable.

    Prints a helpful message when not found. Call this at import time in
    modules that use OCR.
    """
    global TESSERACT_AVAILABLE
    try:
        cmd = get_tesseract_cmd()
        if cmd:
            pytesseract.pytesseract.tesseract_cmd = cmd
            TESSERACT_AVAILABLE = True
            print(f"Using tesseract executable: {cmd}")
        else:
            TESSERACT_AVAILABLE = False
            print(
                "Tesseract executable not found. Install Tesseract OCR or set the environment variable TESSERACT_CMD to its exe path. "
                "On Windows, install from https://github.com/tesseract-ocr/tesseract and ensure tesseract.exe is available."
            )
    except Exception as e:
        TESSERACT_AVAILABLE = False
        print(f"Error configuring Tesseract: {e}")


# Attempt auto-configuration on import so other modules don't need to do it.
configure_tesseract()

def calculate_file_hash(file_path, chunk_size=8192):
    """Calculate SHA-256 hash of a file's content."""
    sha256_hash = hashlib.sha256()
    with open(file_path, 'rb') as f:
        # Read and update hash in chunks to handle large files
        for chunk in iter(lambda: f.read(chunk_size), b""):
            sha256_hash.update(chunk)
    return sha256_hash.hexdigest()

def extract_text_from_image(image_path):
    """Extract text from an image using OCR."""
    try:
        if not TESSERACT_AVAILABLE:
            print("Skipping image OCR: Tesseract not available.")
            return ""
        return pytesseract.image_to_string(Image.open(image_path))
    except Exception as e:
        print(f"Error extracting text from image: {e}")
        return ""

def extract_text_from_pdf(pdf_path):
    """Extract text from a PDF file."""
    try:
        # Convert PDF to image and then extract text
        images = convert_from_bytes(open(pdf_path, 'rb').read())
        text = ""
        for img in images:
            if not TESSERACT_AVAILABLE:
                print("Skipping PDF OCR: Tesseract not available.")
                return ""
            text += pytesseract.image_to_string(img)
        return text
    except Exception as e:
        print(f"Error extracting text from PDF: {e}")
        return ""

def get_file_content_fingerprint(file_path):
    """Get a fingerprint of the file's content for comparison."""
    try:
        # First, get the file's hash
        file_hash = calculate_file_hash(file_path)
        
        # Then try to extract text content if it's a supported document type
        kind = filetype.guess(file_path)
        if kind is None:
            return file_hash
            
        mime_type = kind.mime
        
        if mime_type.startswith('image/'):
            text_content = extract_text_from_image(file_path)
        elif mime_type == 'application/pdf':
            text_content = extract_text_from_pdf(file_path)
        else:
            # For other file types, just use the hash
            return file_hash
            
        # Combine file hash and text content for better detection
        if text_content.strip():
            text_hash = hashlib.sha256(text_content.encode('utf-8')).hexdigest()
            return f"{file_hash}:{text_hash}"
            
        return file_hash
        
    except Exception as e:
        print(f"Error generating file fingerprint: {e}")
        return calculate_file_hash(file_path)  # Fallback to simple hash

def is_similar_content(file1_path, file2_path, similarity_threshold=0.9):
    """
    Compare two files to determine if they have similar content.
    Returns True if the files are considered similar based on the threshold.
    """
    try:
        # First, compare file sizes - if they're very different, they're not the same
        size1 = os.path.getsize(file1_path)
        size2 = os.path.getsize(file2_path)
        
        # If sizes differ by more than 10%, they're likely different files
        if abs(size1 - size2) / max(size1, 1) > 0.1:
            return False
            
        # If sizes are similar, compare content hashes
        hash1 = calculate_file_hash(file1_path)
        hash2 = calculate_file_hash(file2_path)
        
        if hash1 == hash2:
            return True
            
        # If hashes don't match but sizes are similar, try content analysis
        try:
            # For text-based files, compare content
            kind1 = filetype.guess(file1_path)
            kind2 = filetype.guess(file2_path)
            
            if kind1 and kind2 and kind1.mime == kind2.mime:
                if kind1.mime.startswith('text/'):
                    with open(file1_path, 'r', encoding='utf-8', errors='ignore') as f1, \
                         open(file2_path, 'r', encoding='utf-8', errors='ignore') as f2:
                        content1 = f1.read()
                        content2 = f2.read()
                        
                        # Simple content similarity check
                        if content1 == content2:
                            return True
                            
                        # More advanced content comparison could be added here
                        # For example, using difflib or other similarity metrics
                        
        except Exception as e:
            print(f"Error in content comparison: {e}")
            
        return False
        
    except Exception as e:
        print(f"Error comparing files: {e}")
        return False
