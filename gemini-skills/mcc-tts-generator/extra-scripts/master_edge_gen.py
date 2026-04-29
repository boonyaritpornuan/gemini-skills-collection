import os
import asyncio
import edge_tts
import subprocess
import time

# --- Configuration ---
SOURCE_DIR = "/sdcard/Download/เตรียมสอบนักทรัพยากรบุคคล_FINAL_TEXT"
OUTPUT_BASE = os.path.join(SOURCE_DIR, "Audio_Complete")
TEMP_DIR = os.path.join(SOURCE_DIR, "temp_edge_chunks")
PROGRESS_FILE = os.path.join(SOURCE_DIR, "progress_log_edge.txt")
CHUNK_SIZE = 4000
VOICE = "th-TH-PremwadeeNeural"
RATE = "+10%" # Roughly 1.1x

os.makedirs(OUTPUT_BASE, exist_ok=True)
os.makedirs(TEMP_DIR, exist_ok=True)

def log_progress(msg):
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    full_msg = f"[{timestamp}] {msg}"
    print(full_msg)
    with open(PROGRESS_FILE, "a", encoding="utf-8") as f:
        f.write(full_msg + "\n")

async def generate_chunk(text, filename):
    communicate = edge_tts.Communicate(text, VOICE, rate=RATE)
    await communicate.save(filename)

def merge_chunks(chunk_files, output_file):
    if not chunk_files: return False
    list_file = os.path.join(TEMP_DIR, "ffmpeg_list.txt")
    with open(list_file, "w", encoding="utf-8") as f:
        for cf in chunk_files:
            f.write(f"file '{cf}'\n")
    try:
        cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", list_file, "-c", "copy", output_file]
        subprocess.run(cmd, check=True, capture_output=True)
        return True
    except Exception as e:
        log_progress(f"Merge Error: {e}")
        return False

async def process_files():
    files = sorted([f for f in os.listdir(SOURCE_DIR) if f.endswith(".txt")])
    
    for filename in files:
        file_id = filename.split('_')[0]
        final_output = os.path.join(OUTPUT_BASE, filename.replace(".txt", ".mp3"))
        
        if os.path.exists(final_output):
            log_progress(f"Skipping {filename}: Already exists.")
            continue
            
        log_progress(f"Processing: {filename}")
        with open(os.path.join(SOURCE_DIR, filename), "r", encoding="utf-8") as f:
            full_text = f.read()
            
        chunks = [full_text[i:i+CHUNK_SIZE] for i in range(0, len(full_text), CHUNK_SIZE)]
        log_progress(f"  - Total chunks: {len(chunks)}")
        
        chunk_files = []
        for idx, chunk_text in enumerate(chunks):
            chunk_filename = os.path.join(TEMP_DIR, f"{file_id}_part_{idx}.mp3")
            if not os.path.exists(chunk_filename):
                log_progress(f"  - Generating chunk {idx+1}/{len(chunks)}...")
                try:
                    await generate_chunk(chunk_text, chunk_filename)
                except Exception as e:
                    log_progress(f"    - Chunk Error: {e}")
                    continue
            chunk_files.append(chunk_filename)
            
        if chunk_files:
            log_progress(f"  - Merging into {final_output}...")
            if merge_chunks(chunk_files, final_output):
                log_progress(f"DONE: {filename}")
                for cf in chunk_files: os.remove(cf)
            else:
                log_progress(f"FAILED MERGE: {filename}")

if __name__ == "__main__":
    asyncio.run(process_files())
