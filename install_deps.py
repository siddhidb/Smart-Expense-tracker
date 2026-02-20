import subprocess
import sys

def install_packages():
    # Base packages
    packages = [
        'flask==2.3.3',
        'flask-sqlalchemy==3.1.1',
        'flask-login==0.6.2',
        'flask-wtf==1.2.1',
        'werkzeug==2.3.7',
        'python-dotenv==1.0.0',
        'pillow==10.0.1',
        'pypdf2==3.0.1',
        'python-magic==0.4.27',
        'scikit-learn==1.3.0',
        'numpy==1.24.3',
        'pandas==2.0.3',
        'python-jose==3.3.0',
        'passlib==1.7.4',
        'python-multipart==0.0.6',
        'python-docx==0.8.11',
        'opencv-python-headless==4.8.0.74',
        'tensorflow==2.13.0',
        'pytesseract==0.3.10',
        'pdf2image==1.16.3',
        'python-magic-bin==0.4.14; sys_platform == "win32"',
        'filetype==1.2.0',
        'email-validator==2.0.0.post2',
        'mako==1.2.4',
        'sqlalchemy==2.0.21',
        'flask-migrate==4.0.5',
        'alembic==1.12.1'
    ]
    
    for package in packages:
        try:
            print(f"Installing {package}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        except subprocess.CalledProcessError as e:
            print(f"Error installing {package}: {e}")
            return False
    
    print("\n✅ All packages installed successfully!")
    return True

if __name__ == "__main__":
    print("Starting package installation...\n")
    if install_packages():
        print("\nInstallation completed successfully!")
    else:
        print("\n⚠️ Some packages failed to install. Please check the output above.")
