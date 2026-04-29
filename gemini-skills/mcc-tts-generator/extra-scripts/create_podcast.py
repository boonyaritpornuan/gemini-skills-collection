import sys
import os
# Add local library path
sys.path.append(os.path.join(os.getcwd(), 'libs'))

import re
import time
import google.generativeai as genai
from gtts import gTTS

# Setup Gemini
API_KEY = "AIzaSyCi8HhLTjPzmHWesrR7MDJCrHBgClyxTfs"
genai.configure(api_key=API_KEY)
model = genai.GenerativeModel('gemini-1.5-flash')

input_file = "hr_book.txt"
output_dir = "storage/shared/projects/ไฟล์เสียงเตรียมสอบนักทรัพยากรบุคคล"
os.makedirs(output_dir, exist_ok=True)

with open(input_file, "r", encoding="utf-8") as f:
    full_text = f.read()

# Define section markers based on the table of contents we saw
sections = [
    ("01_จริยธรรมข้าราชการครู", "ประมวลจริยธรรมข้าราชการครูและบุคลากรทางการศึกษา"),
    ("02_พรบ_ข้อมูลข่าวสาร_2540", "พระราชบัญญัติข้อมูลข่าวสารของราชการ พ.ศ. 2540"),
    ("03_พรบ_การศึกษาแห่งชาติ", "สรุปสาระสําคัญพระราชบัญญัติการศึกษาแห่งชาติ"),
    ("04_การบริหารงานภาครัฐดิจิทัล", "พระราชบัญญัติ การบริหารงานและการให้บริการภาครัฐผ่านระบบดิจิทัล"),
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

def get_podcast_script(content):
    prompt = f"""
    คุณเป็นติวเตอร์สอบราชการที่เก่งที่สุดในประเทศไทย 
    จงสรุปเนื้อหาที่ได้รับต่อไปนี้ให้กลายเป็น 'บทพูดพอดคาสต์' (Podcast Script) สำหรับฟังตอนเตรียมสอบ
    ข้อกำหนด:
    1. ใช้ภาษาที่เป็นกันเอง เหมือนพี่ติวให้น้อง
    2. เน้นจุดที่มักจะออกสอบบ่อยๆ
    3. เรียบเรียงให้ฟังง่าย ลื่นไหล ไม่ยาวจนเกินไป (ประมาณ 3-5 นาทีการอ่าน)
    4. ไม่ต้องมีเสียงดนตรีประกอบ ให้เน้นแต่คำพูด
    
    เนื้อหา: {content[:15000]}  # Limit content per section for safety
    """
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        print(f"Gemini API Error: {e}")
        return content[:5000] # Fallback to raw text if API fails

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
    
    section_content = full_text[start_idx:end_idx].strip()
    
    print(f"Working on: {name}")
    
    # 1. Ask Gemini to rewrite as a podcast script
    script = get_podcast_script(section_content)
    
    # 2. Save script text for reference
    with open(os.path.join(output_dir, f"{name}.txt"), "w", encoding="utf-8") as f:
        f.write(script)
        
    # 3. Convert to Audio
    audio_path = os.path.join(output_dir, f"{name}.mp3")
    if not os.path.exists(audio_path):
        try:
            tts = gTTS(text=script, lang='th')
            tts.save(audio_path)
            print(f"Saved Podcast: {audio_path}")
        except Exception as e:
            print(f"TTS Error on {name}: {e}")
            
    time.sleep(2) # Avoid hitting rate limits

print("Podcast series creation finished!")
