import json
import asyncio
import edge_tts
import os
import subprocess

async def main():
    with open('podcast_script_test.json', 'r', encoding='utf-8') as f:
        script = json.load(f)
    
    voices = {
        'A': 'th-TH-NiwatNeural',
        'B': 'th-TH-PremwadeeNeural'
    }
    
    os.makedirs('temp_podcast', exist_ok=True)
    
    chunk_files = []
    for i, turn in enumerate(script):
        speaker = turn['speaker']
        text = turn['text']
        voice = voices[speaker]
        filename = f'temp_podcast/turn_{i:03d}.mp3'
        
        print(f'Generating {speaker}: {text[:30]}...')
        communicate = edge_tts.Communicate(text, voice, rate='+10%')
        await communicate.save(filename)
        chunk_files.append(filename)
    
    # Merge using ffmpeg
    with open('temp_podcast/list.txt', 'w') as f:
        for cf in chunk_files:
            f.write(f"file '{os.path.abspath(cf)}'\n")
            
    output_file = '/sdcard/Download/เตรียมสอบนักทรัพยากรบุคคล/Podcast_Sample_Test.mp3'
    cmd = ['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', 'temp_podcast/list.txt', '-c', 'copy', output_file]
    subprocess.run(cmd, check=True)
    print(f'Podcast complete: {output_file}')

if __name__ == "__main__":
    asyncio.run(main())
