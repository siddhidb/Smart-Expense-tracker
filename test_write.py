import os

def test_write():
    # Test writing to current directory
    try:
        with open('test_write_current.txt', 'w') as f:
            f.write('Test write to current directory')
        print("Successfully wrote to current directory")
        os.remove('test_write_current.txt')
    except Exception as e:
        print(f"Failed to write to current directory: {e}")
    
    # Test writing to instance directory
    os.makedirs('instance', exist_ok=True)
    try:
        with open('instance/test_write_instance.txt', 'w') as f:
            f.write('Test write to instance directory')
        print("Successfully wrote to instance directory")
        os.remove('instance/test_write_instance.txt')
    except Exception as e:
        print(f"Failed to write to instance directory: {e}")

if __name__ == "__main__":
    test_write()
