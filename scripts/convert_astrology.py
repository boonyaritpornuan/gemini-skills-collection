import os
import subprocess
import shutil

SOURCE_DIR = os.path.expanduser("~/astrology_knowledge")
TARGET_DIR = os.path.expanduser("~/astrology_knowledge_text")

def convert_doc(filepath, target_path):
    try:
        result = subprocess.run(["antiword", filepath], capture_output=True, text=True)
        if result.returncode != 0 or not result.stdout.strip():
            result = subprocess.run(["catdoc", filepath], capture_output=True, text=True)
        
        with open(target_path, "w", encoding="utf-8") as f:
            f.write(result.stdout)
        return True
    except Exception as e:
        print(f"Failed to convert {filepath}: {e}")
        return False

def convert_pdf(filepath, target_path):
    try:
        subprocess.run(["pdftotext", "-layout", filepath, target_path], check=True)
        return True
    except Exception as e:
        print(f"Failed to convert {filepath}: {e}")
        return False

def convert_txt(filepath, target_path):
    try:
        shutil.copy2(filepath, target_path)
        return True
    except Exception as e:
        print(f"Failed to copy {filepath}: {e}")
        return False

def main():
    os.makedirs(TARGET_DIR, exist_ok=True)
    count = 0

    for root, dirs, files in os.walk(SOURCE_DIR):
        for file in files:
            source_path = os.path.join(root, file)
            # Create a flat hierarchy in the target directory for easier RTK reading, 
            # prefixing with the parent folder name to avoid collisions
            parent_name = os.path.basename(root)
            if parent_name == "astrology_knowledge":
                safe_name = file
            else:
                safe_name = f"{parent_name}_{file}"
            
            target_name = os.path.splitext(safe_name)[0] + ".txt"
            target_path = os.path.join(TARGET_DIR, target_name)
            
            # Skip if already exists
            if os.path.exists(target_path):
                continue
                
            success = False
            ext = file.lower()
            if ext.endswith(".doc"):
                success = convert_doc(source_path, target_path)
            elif ext.endswith(".pdf"):
                success = convert_pdf(source_path, target_path)
            elif ext.endswith(".txt") or ext.endswith(".md"):
                success = convert_txt(source_path, target_path)
            
            if success:
                count += 1
                print(f"Converted: {safe_name} -> {target_name}")

    print(f"\nSuccessfully converted {count} files to {TARGET_DIR}")

if __name__ == "__main__":
    main()
