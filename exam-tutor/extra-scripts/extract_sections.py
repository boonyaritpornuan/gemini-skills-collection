import re
import os

def extract_content(input_file, output_dir):
    with open(input_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    # Identifiers for start and end of content
    # We want to keep Summaries and Full Acts, but skip "แนวข้อสอบ" and "เฉลย"
    skip_patterns = [
        r'แนวข้อสอบ',
        r'เฉลยแนวข้อสอบ',
        r'เฉลยข้อสอบ',
        r'ข้อสอบแนวข้อสอบ'
    ]
    
    # Common headers to identify sections
    headers = [
        "ประมวลจริยธรรมข้าราชการครูและบุคลากรทางการศึกษา",
        "พระราชบัญญัติข้อมูลข่าวสารของราชการ พ.ศ. 2540",
        "พระราชบัญญัติการศึกษาแห่งชาติ",
        "พระราชบัญญัติ การบริหารงานและการให้บริการภาครัฐผ่านระบบดิจิทัล",
        "พระราชบัญญัติระเบียบบริหารราชการ กระทรวงศึกษาธิการ",
        "พระราชบัญญัติระเบียบข้าราชการครูและบุคลากรทางการศึกษา",
        "พระราชกฤษฎีกาว่าด้วยหลักเกณฑ์และวิธีการบริหารกิจการบ้านเมืองที่ดี",
        "ระเบียบสํานักนายกรัฐมนตรีว่าด้วยงานสารบรรณ",
        "ระเบียบสํานักนายกรัฐมนตรีว่าด้วยการลาของข้าราชการ",
        "ยุทธศาสตร์ชาติ",
        "ความรู้เกี่ยวกับ วิสัยทัศน์ พันธกิจ",
        "ความรู้เกี่ยวกับการวางแผนอัตรากําลัง",
        "ความรู้เกี่ยวกับการบริหารและพัฒนาทรัพยากรบุคคลภาครัฐ",
        "ระเบียบสํานักนายกรัฐมนตรีว่าด้วยการรักษาความลับของทางราชการ",
        "ระเบียบสํานักนายกรัฐมนตรีว่าด้วยการรักษาความปลอดภัยแห่งชาติ"
    ]

    os.makedirs(output_dir, exist_ok=True)
    
    current_section = None
    current_content = []
    section_count = 0

    for line in lines:
        clean_line = line.strip()
        if not clean_line:
            continue
            
        # Check if line is a header we want to start a section with
        is_header = False
        for h in headers:
            if h in clean_line and not any(re.search(p, clean_line) for p in skip_patterns) and len(clean_line) < 200:
                # Potential new section
                if current_section:
                    # Save previous section
                    save_section(current_section, current_content, output_dir, section_count)
                
                section_count += 1
                current_section = clean_line.split('…')[0].strip() # Clean dots if any
                current_content = [line]
                is_header = True
                break
        
        if is_header:
            continue
            
        # Check if we should stop recording (if we hit a skip pattern)
        if any(re.search(p, clean_line) for p in skip_patterns):
            if current_section:
                save_section(current_section, current_content, output_dir, section_count)
                current_section = None
                current_content = []
            continue
            
        if current_section:
            current_content.append(line)

    # Save last section
    if current_section:
        save_section(current_section, current_content, output_dir, section_count)

def save_section(name, content, output_dir, count):
    # Sanitize filename
    safe_name = re.sub(r'[\\/*?:"<>|]', "", name)[:50].strip()
    filename = f"{count:02d}_{safe_name}.txt"
    filepath = os.path.join(output_dir, filename)
    
    # Basic cleaning of content lines
    cleaned_content = []
    for line in content:
        # Skip lines that look like page numbers or footers
        if re.match(r'^-?\s*\d+\s*-?$', line.strip()): continue
        if "รวบรวมโดย" in line: continue
        cleaned_content.append(line)
        
    with open(filepath, 'w', encoding='utf-8') as f:
        f.writelines(cleaned_content)
    print(f"Saved: {filename}")

if __name__ == "__main__":
    extract_content("hr_book.txt", "extracted_sections")
