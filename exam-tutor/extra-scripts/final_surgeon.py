import re
import os

def final_surgeon_clean(text):
    # 1. First Pass: Fix Thai characters and basic OCR garbage
    text = text.replace('\u0e4d\u0e32', '\u0e33') # Sara Am
    text = re.sub(r'\.{2,}', '', text) # Remove dots
    text = re.sub(r'_{2,}', '', text) # Remove lines
    
    # 2. Block Removal: Identify and remove exam blocks
    # Logic: If a block has "ก. ข. ค. ง." or starts with "ข้อสอบ" / "เฉลย", remove it.
    lines = text.split('\n')
    cleaned_lines = []
    
    # Simple state machine to skip exam questions
    skip_mode = False
    
    for i, line in enumerate(lines):
        l = line.strip()
        if not l: continue
        
        # Detect start of exam question (e.g. "1. ", "10. ")
        is_question_start = re.match(r'^\d+[\.\)]', l)
        # Detect choices
        has_choices = any(c in l for c in ['ก.', 'ข.', 'ค.', 'ง.'])
        # Detect Exam/Answer headers
        is_exam_header = any(x in l for x in ["แนวข้อสอบ", "เฉลย", "ข้อใด", "ข้อที่"])
        
        if is_question_start or is_exam_header or has_choices:
            skip_mode = True
            continue
            
        # If we are in skip mode, check if we should come out
        # We come out if the line looks like a proper Thai sentence or Law Article
        is_content_start = any(x in l for x in ["มาตรา", "หมวดที่", "สรุปสาระสำคัญ", "ส่วนที่", "บทบัญญัติ"])
        
        if skip_mode:
            if is_content_start:
                skip_mode = False
            else:
                # If it's just a long paragraph, it might be content, but usually exams are short
                if len(l) > 100 and not has_choices:
                    skip_mode = False
                else:
                    continue
        
        # Additional cleanup for names and footers
        if any(x in l for x in ["รวบรวม", "แอดมินดิษฐ์", "จัดทาโดย"]):
            continue
            
        cleaned_lines.append(line)

    # 3. Spacing Fix: Re-merge broken sentences
    # Thai OCR often breaks lines mid-word. 
    # We'll merge lines that don't end with whitespace or logical breaks.
    final_content = []
    current_para = ""
    
    for line in cleaned_lines:
        line = line.strip()
        if not line: continue
        
        if not current_para:
            current_para = line
        else:
            # If current_para ends with a Thai char and line starts with one, they might be same word
            # But if it starts with a number or specific bullet, it's a new paragraph
            if re.match(r'^[•\-\d]', line) or any(x in line for x in ["มาตรา", "หมวด"]):
                final_content.append(current_para)
                current_para = line
            else:
                # Heuristic: if current_para is short, it might be a header, keep separate
                if len(current_para) < 30:
                    final_content.append(current_para)
                    current_para = line
                else:
                    # Merge with a single space
                    current_para += " " + line
                    
    if current_para:
        final_content.append(current_para)
        
    return "\n\n".join(final_content)

# Apply to the WHOLE book and then split by major Article keywords
def process_full_book(input_file):
    with open(input_file, 'r', encoding='utf-8') as f:
        full_raw = f.read()
    
    clean_text = final_surgeon_clean(full_raw)
    
    output_dir = "/sdcard/Download/เตรียมสอบนักทรัพยากรบุคคล_Clean_v5"
    os.makedirs(output_dir, exist_ok=True)
    
    # Now split the clean text into files based on major law names
    law_keywords = [
        "ข้อมูลข่าวสารของราชการ",
        "การศึกษาแห่งชาติ",
        "การบริหารงานและการให้บริการภาครัฐผ่านระบบดิจิทัล",
        "ระเบียบบริหารราชการกระทรวงศึกษาธิการ",
        "ระเบียบข้าราชการครูและบุคลากรทางการศึกษา",
        "หลักเกณฑ์และวิธีการบริหารกิจการบ้านเมืองที่ดี",
        "งานสารบรรณ",
        "การลาของข้าราชการ",
        "ยุทธศาสตร์ชาติ 20 ปี",
        "วิสัยทัศน์ พันธกิจ",
        "การวางแผนอัตรากำลัง",
        "การรักษาความลับ",
        "การรักษาความปลอดภัย"
    ]
    
    # Find positions of all laws in the cleaned text
    positions = []
    for kw in law_keywords:
        for m in re.finditer(kw, clean_text):
            positions.append((m.start(), kw))
    
    positions.sort()
    
    for i in range(len(positions)):
        start_pos = positions[i][0]
        end_pos = positions[i+1][0] if i+1 < len(positions) else len(clean_text)
        
        name = positions[i][1].replace(" ", "_")
        content = clean_text[start_pos:end_pos].strip()
        
        if len(content) > 100: # Only save substantial parts
            filename = f"{i+1:02d}_{name}.txt"
            with open(os.path.join(output_dir, filename), 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"Exported: {filename}")

process_full_book("hr_book.txt")
