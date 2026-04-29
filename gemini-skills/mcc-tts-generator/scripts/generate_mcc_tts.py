import os
import requests
import urllib.parse
import time
import subprocess

# --- Configuration ---
SOURCE_DIR = "/sdcard/Download/เตรียมสอบนักทรัพยากรบุคคล"
OUTPUT_BASE = os.path.join(SOURCE_DIR, "Audio_Complete")
TEMP_DIR = os.path.join(SOURCE_DIR, "temp_chunks")
PROGRESS_FILE = os.path.join(SOURCE_DIR, "progress_log.txt")
CHUNK_SIZE = 4500  # API limit is 5000, 4500 is safer
RATE_LIMIT_WAIT = 15 # Seconds to wait between requests (5 per min rule)
VOICE = "th-TH-PremwadeeNeural"
RATE = "1.1"

os.makedirs(OUTPUT_BASE, exist_ok=True)
os.makedirs(TEMP_DIR, exist_ok=True)

def log_progress(msg):
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    full_msg = f"[{timestamp}] {msg}"
    print(full_msg)
    with open(PROGRESS_FILE, "a", encoding="utf-8") as f:
        f.write(full_msg + "\n")

def get_audio_chunk(text, filename):
    url = f"https://moodle.mcc.ac.th/tts-api/api/tts?text={urllib.parse.quote(text)}&voice={VOICE}&rate={RATE}&pitch=0"
    try:
        response = requests.get(url, timeout=60)
        if response.status_code == 200:
            with open(filename, 'wb') as f:
                f.write(response.content)
            return True
        else:
            log_progress(f"Error: API returned status {response.status_code}")
            return False
    except Exception as e:
        log_progress(f"Exception during API call: {e}")
        return False

def merge_chunks(chunk_files, output_file):
    if not chunk_files:
        return False
    
    # Create a file list for ffmpeg
    list_file = os.path.join(TEMP_DIR, "ffmpeg_list.txt")
    with open(list_file, "w", encoding="utf-8") as f:
        for cf in chunk_files:
            # Escape single quotes for ffmpeg
            safe_path = cf.replace("'", "'\\''")
            f.write(f"file '{safe_path}'\n")
    
    try:
        # -y to overwrite, -f concat to join files
        cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", list_file, "-c", "copy", output_file]
        subprocess.run(cmd, check=True, capture_output=True)
        return True
    except subprocess.CalledProcessError as e:
        log_progress(f"FFmpeg Merge Error: {e.stderr.decode()}")
        return False

def process_files():
    files = sorted([f for f in os.listdir(SOURCE_DIR) if f.endswith(".txt")])
    
    for filename in files:
        file_id = filename.split('_')[0]
        final_output = os.path.join(OUTPUT_BASE, filename.replace(".txt", ".mp3"))
        
        # Skip if already exists
        if os.path.exists(final_output):
            log_progress(f"Skipping {filename}: Already exists.")
            continue
            
        log_progress(f"Starting: {filename}")
        
        with open(os.path.join(SOURCE_DIR, filename), "r", encoding="utf-8") as f:
            full_text = f.read()
            
        # Split text into chunks
        chunks = [full_text[i:i+CHUNK_SIZE] for i in range(0, len(full_text), CHUNK_SIZE)]
        log_progress(f"  - Total chunks to process: {len(chunks)}")
        
        chunk_files = []
        success = True
        
        for idx, chunk_text in enumerate(chunks):
            chunk_filename = os.path.join(TEMP_DIR, f"{file_id}_part_{idx}.mp3")
            
            # Check if chunk already exists (for resume)
            if os.path.exists(chunk_filename):
                chunk_files.append(chunk_filename)
                continue
                
            log_progress(f"  - Generating chunk {idx+1}/{len(chunks)}...")
            
            # Retry logic
            retries = 3
            while retries > 0:
                if get_audio_chunk(chunk_text, chunk_filename):
                    chunk_files.append(chunk_filename)
                    break
                else:
                    retries -= 1
                    log_progress(f"    - Failed. Retrying... ({retries} left)")
                    time.sleep(30) # Wait longer on fail
            
            if retries == 0:
                log_progress(f"CRITICAL ERROR: Failed to generate chunk {idx} for {filename}")
                success = False
                break
                
            # Respect rate limit
            time.sleep(RATE_LIMIT_WAIT)
            
        if success:
            log_progress(f"  - Merging {len(chunk_files)} chunks into {final_output}...")
            if merge_chunks(chunk_files, final_output):
                log_progress(f"DONE: {filename}")
                # Clean up chunks
                for cf in chunk_files:
                    try: os.remove(cf)
                    except: pass
            else:
                log_progress(f"ERROR: Failed to merge {filename}")

if __name__ == "__main__":
    process_files()
