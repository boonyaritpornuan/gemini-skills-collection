import re
import os

def is_exam_pattern(text):
    # Pattern for exam questions like "1. ...." followed by "ก. ข. ค. ง."
    has_number = re.search(r'^\d+[\.\)]', text.strip())
    has_choices = any(c in text for c in ['ก.', 'ข.', 'ค.', 'ง.'])
    return has_number and has_choices

def smart_extract(input_file):
    with open(input_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    sections = {
        "01_ประมวลจริยธรรม": "ประมวลจริยธรรมข้าราชการครู",
        "02_พรบ_ข้อมูลข่าวสาร": "พระราชบัญญัติข้อมูลข่าวสารของราชการ พ.ศ. 2540",
        "03_พรบ_การศึกษาแห่งชาติ": "พระราชบัญญัติการศึกษาแห่งชาติ พ.ศ. 2542",
        "04_การบริหารภาครัฐดิจิทัล": "พระราชบัญญัติการบริหารงานและการให้บริการภาครัฐผ่านระบบดิจิทัล",
        "05_พรบ_ระเบียบบริหารราชการ_ศธ": "พระราชบัญญัติระเบียบบริหารราชการกระทรวงศึกษาธิการ",
        "06_พรบ_ระเบียบข้าราชการครู": "พระราชบัญญัติระเบียบข้าราชการครูและบุคลากรทางการศึกษา",
        "07_พรบ_บริหารกิจการบ้านเมืองที่ดี": "พระราชกฤษฎีกาว่าด้วยหลักเกณฑ์และวิธีการบริหารกิจการบ้านเมืองที่ดี",
        "08_ระเบียบงานสารบรรณ": "ระเบียบสำนักนายกรัฐมนตรีว่าด้วยงานสารบรรณ",
        "09_ระเบียบการลา": "ระเบียบสำนักนายกรัฐมนตรีว่าด้วยการลาของข้าราชการ",
        "10_ยุทธศาสตร์ชาติ": "ยุทธศาสตร์ชาติ 20 ปี",
        "11_วิสัยทัศน์_สพฐ": "วิสัยทัศน์ พันธกิจ โครงสร้าง อำนาจหน้าที่",
        "12_การวางแผนอัตรากำลัง": "การวางแผนอัตรากำลัง",
        "13_การบริหารทรัพยากรบุคคล": "การบริหารและพัฒนาทรัพยากรบุคคล",
        "14_การรักษาความลับ": "ระเบียบสำนักนายกรัฐมนตรีว่าด้วยการรักษาความลับ",
        "15_การรักษาความปลอดภัย": "ระเบียบสำนักนายกรัฐมนตรีว่าด้วยการรักษาความปลอดภัยแห่งชาติ"
    }

    output_dir = "study_materials_ultra_clean"
    os.makedirs(output_dir, exist_ok=True)

    current_section = None
    captured_content = []
    
    # Pre-process: Clean Thai Sara Am and lines
    cleaned_lines = []
    for line in lines:
        l = line.replace('\u0e4d\u0e32', '\u0e33').strip()
        if l: cleaned_lines.append(l)

    for i, line in enumerate(cleaned_lines):
        # Detect Section Start
        for sid, keyword in sections.items():
            if keyword in line and len(line) < 150:
                # Check if this is not a question about the law
                if not is_exam_pattern(line):
                    # Potential start of real content
                    # We only switch if we are not already in a section or hit a major keyword
                    # This is simple; we'll refine by saving previous
                    if current_section:
                        save_content(current_section, captured_content, output_dir)
                    current_section = sid
                    captured_content = [line]
                    break
        else:
            if current_section:
                # Filter out Exam Questions inside a section
                # Look ahead for choices if it starts with a number
                is_exam = False
                if re.match(r'^\d+[\.\)]', line):
                    # Check next 5 lines for choices
                    for j in range(i, min(i+6, len(cleaned_lines))):
                        if any(c in cleaned_lines[j] for c in ['ก.', 'ข.', 'ค.', 'ง.']):
                            is_exam = True
                            break
                
                if not is_exam and not any(c in line for c in ['ก.', 'ข.', 'ค.', 'ง.']):
                    captured_content.append(line)

    if current_section:
        save_content(current_section, captured_content, output_dir)

def save_content(name, content, output_dir):
    if len(content) < 5: return # Skip very small fragments
    
    final_text = "\n".join(content)
    # Final filter: If the text contains too many ก. ข. ค. ง. relative to its size, it's an exam
    if final_text.count('ก.') > 10: return 

    with open(os.path.join(output_dir, f"{name}.txt"), 'w', encoding='utf-8') as f:
        f.write(final_text)
    print(f"Saved Ultra Cleaned: {name}.txt")

smart_extract("hr_book.txt")
