import os
import re
import time
import subprocess
import json
from gtts import gTTS

API_KEY = "AIzaSyCi8HhLTjPzmHWesrR7MDJCrHBgClyxTfs"
input_file = "hr_book.txt"
output_dir = "storage/shared/projects/ไฟล์เสียงเตรียมสอบนักทรัพยากรบุคคล"
os.makedirs(output_dir, exist_ok=True)

with open(input_file, "r", encoding="utf-8") as f:
    full_text = f.read()

# Improved markers based on TOC
sections = [
    ("01_ประมวลจริยธรรมข้าราชการครู", "ประมวลจริยธรรมข้าราชการครูและบุคลากรทางการศึกษา"),
    ("02_พรบ_ข้อมูลข่าวสาร_2540", "พระราชบัญญัติข้อมูลข่าวสารของราชการ พ.ศ. 2540"),
    ("03_พรบ_การศึกษาแห่งชาติ", "สรุปสาระสําคัญพระราชบัญญัติการศึกษาแห่งชาติ"),
    ("04_การบริหารภาครัฐดิจิทัล", "พระราชบัญญัติ การบริหารงานและการให้บริการภาครัฐผ่านระบบดิจิทัล"),
    ("05_พรบ_ระเบียบบริหารราชการ_ศธ", "สรุปสาระสําคัญพระราชบัญญัติระเบียบบริหารราชการ กระทรวงศึกษาธิการ"),
    ("06_พรบ_ระเบียบข้าราชการครู", "สรุปสาระสําคัญพระราชบัญญัติระเบียบข้าราชการครูและบุคลากรทางการศึกษา"),
    ("07_พรบ_บริหารกิจการบ้านเมืองที่ดี", "พระราชกฤษฎีกาว่าด้วยหลักเกณฑ์และวิธีการบริหารกิจการบ้านเมืองที่ดี"),
    ("08_ระเบียบงานสารบรรณ", "ระเบียบสํานักนายกรัฐมนตรีว่าด้วยงานสารบรรณ"),
    ("09_ระเบียบการลาข้าราชการ", "ระเบียบสํานักนายกรัฐมนตรีว่าด้วยการลาของข้าราชการ"),
    ("10_ยุทธศาสตร์ชาติ_20ปี", "กรอบยุทธศาสตร์ชาติระยะ 20 ปี"),
    ("11_วิสัยทัศน์_สพฐ_และ_ศธ", "ความรู้เกี่ยวกับ วิสัยทัศน์ พันธกิจ โครงสร้าง อํานาจหน้าที่ ภารกิจ"),
    ("12_การวางแผนอัตรากำลัง", "ความรู้เกี่ยวกับการวางแผนอัตรากําลัง การสรรหาและบรรจุแต่งตั้ง"),
    ("13_การบริหารทรัพยากรบุคคลภาครัฐ", "ความรู้เกี่ยวกับการบริหารและพัฒนาทรัพยากรบุคคลภาครัฐ"),
    ("14_การบริหารโครงการ_และติดตามผล", "ความรู้เกี่ยวกับการวางแผน การบริหารโครงการและติดตามประเมินผล")
]

def clean_text_via_gemini(text_chunk):
    """Ask Gemini to clean OCR noise but keep ALL relevant study content."""
    prompt = f"""
    คุณเป็นผู้ช่วยจัดทำหนังสือเสียงเตรียมสอบ 
    ภารกิจ: นำข้อความที่ได้รับ (ซึ่งมาจากการสแกน PDF) มาปรับปรุงให้พร้อมสำหรับ 'การอ่านออกเสียง'
    กฎเหล็ก:
    1. ห้ามสรุปย่อเด็ดขาด! ต้องเก็บเนื้อหาทางกฎหมาย และความรู้ทั้งหมดไว้ครบถ้วน
    2. ลบสิ่งที่รบกวนการฟังออก เช่น เลขหน้า (เช่น -1-, -2-), ชื่อผู้จัดทำ (เช่น รวบรวมโดย แอดมินดิษฐ์), และเส้นประ (.....)
    3. จัดรูปแบบประโยคที่ขาดออกจากกันให้ต่อกันอย่างเป็นธรรมชาติ
    4. แก้ไขคำที่สะกดผิดจากการสแกน (ถ้ามี)
    
    ข้อความ:
    {text_chunk}
    """
    data = {"contents": [{"parts": [{"text": prompt}]}]}
    with open("payload.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
        
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={API_KEY}"
    
    try:
        result = subprocess.run([
            "curl", "-s", "-X", "POST", url,
            "-H", "Content-Type: application/json",
            "-d", "@payload.json"
        ], capture_output=True, text=True)
        response_json = json.loads(result.stdout)
        return response_json['candidates'][0]['content']['parts'][0]['text']
    except Exception as e:
        print(f"Gemini API Error: {e}")
        return text_chunk # Fallback to raw text

# Find indices
found_indices = []
for short_name, keyword in sections:
    idx = full_text.find(keyword)
    if idx != -1:
        found_indices.append((idx, short_name))

found_indices.sort(key=lambda x: x[0])

for i in range(len(found_indices)):
    start_idx = found_indices[i][0]
    name = found_indices[i][1]
    end_idx = found_indices[i+1][0] if i + 1 < len(found_indices) else len(full_text)
    
    section_text = full_text[start_idx:end_idx].strip()
    print(f"Processing Section: {name} (Length: {len(section_text)} chars)")
    
    # Process in chunks of 5000 chars to avoid Gemini output limits and keep it full
    chunk_size = 5000
    cleaned_full_text = ""
    for j in range(0, len(section_text), chunk_size):
        chunk = section_text[j:j+chunk_size]
        cleaned_chunk = clean_text_via_gemini(chunk)
        cleaned_full_text += cleaned_chunk + "\n"
        print(f"  - Chunk {j//chunk_size + 1} processed")
        time.sleep(1)

    # Save Cleaned Full Text
    with open(os.path.join(output_dir, f"{name}_FULL.txt"), "w", encoding="utf-8") as f:
        f.write(cleaned_full_text)
    
    # Convert to MP3
    # If text is too long (> 15000 chars), split into parts for MP3
    if len(cleaned_full_text) > 15000:
        parts = [cleaned_full_text[k:k+15000] for k in range(0, len(cleaned_full_text), 15000)]
        for part_idx, part_content in enumerate(parts):
            audio_filename = f"{name}_PART_{part_idx+1}.mp3"
            print(f"  - Generating Audio: {audio_filename}")
            try:
                tts = gTTS(text=part_content, lang='th')
                tts.save(os.path.join(output_dir, audio_filename))
            except Exception as e:
                print(f"    Error: {e}")
    else:
        print(f"  - Generating Audio: {name}.mp3")
        try:
            tts = gTTS(text=cleaned_full_text, lang='th')
            tts.save(os.path.join(output_dir, f"{name}.mp3"))
        except Exception as e:
            print(f"    Error: {e}")

print("Full content audio generation finished!")
