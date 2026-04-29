import json
import asyncio
import edge_tts
import os
import subprocess

async def main():
    # Load script
    with open('podcast_script_test.json', 'r', encoding='utf-8') as f:
        script = json.load(f)
    
    voices = {
        'A': 'th-TH-NiwatNeural',
        'B': 'th-TH-PremwadeeNeural'
    }
    
    os.makedirs('temp_podcast', exist_ok=True)
    
    chunk_files = []
    # Create a short silence file (0.5s) to put between speakers
    silence_file = 'temp_podcast/silence.mp3'
    if not os.path.exists(silence_file):
        subprocess.run(['ffmpeg', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=24000:cl=mono', '-t', '0.5', '-q:a', '9', silence_file], check=True)

    for i, turn in enumerate(script):
        speaker = turn['speaker']
        text = turn['text']
        voice = voices[speaker]
        filename = f'temp_podcast/turn_{i:03d}.mp3'
        
        print(f'Generating {speaker}: {text[:30]}...')
        communicate = edge_tts.Communicate(text, voice, rate='+10%')
        await communicate.save(filename)
        chunk_files.append(filename)
        # Add silence after each turn
        chunk_files.append(silence_file)
    
    # Robust Merge using FFmpeg Filter Complex (re-encoding)
    # This ensures the output is a single, valid MP3 stream
    output_file = '/sdcard/Download/เตรียมสอบนักทรัพยากรบุคคล/Podcast_Sample_V2.mp3'
    
    # Building the ffmpeg command for concatenation with re-encoding
    inputs = []
    filter_complex = ""
    for i, f in enumerate(chunk_files):
        inputs.extend(['-i', f])
        filter_complex += f"[{i}:a]"
    
    filter_complex += f"concat=n={len(chunk_files)}:v=0:a=1[aout]"
    
    cmd = ['ffmpeg', '-y'] + inputs + [
        '-filter_complex', filter_complex,
        '-map', '[aout]',
        '-acodec', 'libmp3lame',
        '-b:a', '64k', # Consistent bitrate
        output_file
    ]
    
    print("Merging with re-encoding...")
    subprocess.run(cmd, check=True, capture_output=True)
    print(f'Podcast complete and verified: {output_file}')

if __name__ == "__main__":
    asyncio.run(main())
