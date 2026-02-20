import os

def check_directory():
    # Get current working directory
    cwd = os.getcwd()
    print(f"Current working directory: {cwd}")
    
    # List all files and directories
    print("\nContents of current directory:")
    for item in os.listdir(cwd):
        item_path = os.path.join(cwd, item)
        if os.path.isfile(item_path):
            print(f"- File: {item} ({os.path.getsize(item_path)} bytes)")
        elif os.path.isdir(item_path):
            print(f"- Directory: {item}")
    
    # Check instance directory
    instance_path = os.path.join(cwd, 'instance')
    print("\nChecking instance directory:")
    if os.path.exists(instance_path):
        print(f"Instance directory exists at: {instance_path}")
        print("Contents of instance directory:")
        for item in os.listdir(instance_path):
            item_path = os.path.join(instance_path, item)
            if os.path.isfile(item_path):
                print(f"  - File: {item} ({os.path.getsize(item_path)} bytes)")
            elif os.path.isdir(item_path):
                print(f"  - Directory: {item}")
    else:
        print("Instance directory does not exist!")

if __name__ == "__main__":
    check_directory()
