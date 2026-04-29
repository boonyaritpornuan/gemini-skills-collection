import subprocess
import os
import sys

# Path to RTK binary we built
RTK_PATH = os.path.expanduser("~/bin/rtk")

def read_with_rtk(file_path, query=None):
    """
    Reads a file using RTK to optimize the content for Piphek.
    If query is provided, it uses RTK's filtering capabilities.
    """
    if not os.path.exists(file_path):
        return f"Error: File {file_path} not found."

    # Construct the command
    # We use 'rtk cat' which is great for summarizing/cleaning text
    cmd = [RTK_PATH, "cat", file_path]
    
    # In the future, we can add --grep or other RTK flags here
    # to filter by the user's specific query.
    
    try:
        # Run RTK and capture output
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return result.stdout
    except subprocess.CalledProcessError as e:
        # Fallback to normal open if RTK fails
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"Error running RTK: {str(e)}"

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python piphek-rtk-reader.py <file_path> [query]")
        sys.exit(1)
    
    path = sys.argv[1]
    q = sys.argv[2] if len(sys.argv) > 2 else None
    print(read_with_rtk(path, q))
