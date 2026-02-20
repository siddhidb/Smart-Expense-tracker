import os

def test_write():
    # Create instance directory if it doesn't exist
    os.makedirs('instance', exist_ok=True)
    
    test_file = os.path.join('instance', 'test_write.txt')
    
    try:
        # Try to write to the file
        with open(test_file, 'w') as f:
            f.write('This is a test file.')
        
        # Verify the file was created
        if os.path.exists(test_file):
            print(f"Successfully created and wrote to: {os.path.abspath(test_file)}")
            
            # Read the file back
            with open(test_file, 'r') as f:
                content = f.read()
                print(f"File content: {content}")
            
            # Delete the test file
            os.remove(test_file)
            print("Test file cleaned up.")
            return True
        else:
            print("Error: File was not created!")
            return False
            
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    test_write()
