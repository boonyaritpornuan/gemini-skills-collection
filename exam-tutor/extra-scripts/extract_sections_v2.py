import re
import os

def extract_content_v2(input_file, output_dir):
    with open(input_file, 'r', encoding='utf-8') as f:
        full_text = f.read()

    # Split the book into major parts based on the main laws/summaries
    # We want to keep everything from the START of a law/summary UNTIL we hit "แนวข้อสอบ"
    
    sections_config = [
        ("01_ประมวลจริยธรรมข้าราชการครู", "ประมวลจริยธรรมข้าราชการครูและบุคลากรทางการศึกษา", "แนวข้อสอบประมวลจริยธรรม"),
        ("02_พรบ_ข้อมูลข่าวสาร_2540", "พระราชบัญญัติข้อมูลข่าวสารของราชการ พ.ศ. 2540", "แนวข้อสอบ พ.ร.บ.ข้อมูลข่าวสาร"),
        ("03_พรบ_การศึกษาแห่งชาติ", "สรุปสาระสําคัญพระราชบัญญัติการศึกษาแห่งชาติ", "แนวข้อสอบพระราชบัญญัติการศึกษาแห่งชาติ"),
        ("04_การบริหารภาครัฐดิจิทัล", "พระราชบัญญัติ การบริหารงานและการให้บริการภาครัฐผ่านระบบดิจิทัล", "แนวข้อสอบพระราชบัญญัติการบริหารงานและการให้บริการภาครัฐผ่านระบบดิจิทัล"),
        ("05_พรบ_ระเบียบบริหารราชการ_ศธ", "สรุปสาระสําคัญพระราชบัญญัติระเบียบบริหารราชการ กระทรวงศึกษาธิการ", "แนวข้อข้อสอบพระราชบัญญัติระเบียบบริหารราชการ"),
        ("06_พรบ_ระเบียบข้าราชการครู", "สรุปสาระสําคัญพระราชบัญญัติระเบียบข้าราชการครูและบุคลากรทางการศึกษา", "แนวข้อสอบพระราชบัญญัติระเบียบข้าราชการครู"),
        ("07_พรบ_บริหารกิจการบ้านเมืองที่ดี", "พระราชกฤษฎีกาว่าด้วยหลักเกณฑ์และวิธีการบริหารกิจการบ้านเมืองที่ดี", "แนวข้อสอบพระราชกฤษฎีกาว่าด้วยหลักเกณฑ์และวิธีการบริหารกิจการบ้านเมืองที่ดี"),
        ("08_ระเบียบงานสารบรรณ", "ระเบียบสํานักนายกรัฐมนตรีว่าด้วยงานสารบรรณ", "แนวข้อสอบระเบียบสํานักนายกรัฐมนตรีว่าด้วยงานสารบรรณ"),
        ("09_ระเบียบการลาข้าราชการ", "สรุปสาระสําคัญระเบียบสํานักนายกรัฐมนตรีว่าด้วยการลาของข้าราชการ", "แนวข้อสอบระเบียบสํานักนายกรัฐมนตรี ว่าด้วยการลาของข้าราชการ"),
        ("10_ยุทธศาสตร์ชาติ_20ปี", "กรอบยุทธศาสตร์ชาติระยะ 20 ปี", "แนวข้อสอบยุทธศาสตร์ชาติ 20 ปี"),
        ("11_วิสัยทัศน์_สพฐ_และ_ศธ", "ความรู้เกี่ยวกับ วิสัยทัศน์ พันธกิจ โครงสร้าง อํานาจหน้าที่ ภารกิจ", "แนวข้อสอบ"), # Generic stop
        ("12_การวางแผนอัตรากำลัง", "ความรู้เกี่ยวกับการวางแผนอัตรากําลัง การสรรหาและบรรจุแต่งตั้ง", "แนวข้อสอบ"),
        ("13_การบริหารทรัพยากรบุคคลภาครัฐ", "ความรู้เกี่ยวกับการบริหารและพัฒนาทรัพยากรบุคคลภาครัฐ", "ระเบียบสํานักนายกรัฐมนตรีว่าด้วยการรักษาความลับ"),
        ("14_การรักษาความลับทางราชการ", "ระเบียบสํานักนายกรัฐมนตรีว่าด้วยการรักษาความลับของทางราชการ", "แนวข้อสอบระเบียบสํานักนายกรัฐมนตรีว่าด้วยการรักษาความลับ"),
        ("15_การรักษาความปลอดภัยแห่งชาติ", "ระเบียบสํานักนายกรัฐมนตรีว่าด้วยการรักษาความปลอดภัยแห่งชาติ", "แนวข้อสอบระเบียบสํานักนายกรัฐมนตรีว่าด้วยการรักษาความปลอดภัยแห่งชาติ")
    ]

    os.makedirs(output_dir, exist_ok=True)
    
    # Process each section
    for i, (filename, start_key, stop_key) in enumerate(sections_config):
        # Find start index (skip TOC if possible by looking for second occurrence or long match)
        # For simplicity, we search for the start_key
        start_matches = [m.start() for m in re.finditer(re.escape(start_key), full_text)]
        if not start_matches:
            print(f"Skipping {filename}: Start key not found")
            continue
            
        # Usually the first occurrence is TOC, second is content. 
        # But for some, content starts immediately.
        # We'll take the match that is followed by more text or further down the file.
        start_idx = start_matches[-1] if len(start_matches) > 1 else start_matches[0]
        
        # Find stop index AFTER start index
        search_area = full_text[start_idx:]
        stop_match = re.search(re.escape(stop_key), search_area)
        
        if stop_match:
            end_idx = start_idx + stop_match.start()
        else:
            # If no stop key, take until next section start or end of file
            if i + 1 < len(sections_config):
                next_start_key = sections_config[i+1][1]
                next_start_match = re.search(re.escape(next_start_key), search_area)
                if next_start_match:
                    end_idx = start_idx + next_start_match.start()
                else:
                    end_idx = len(full_text)
            else:
                end_idx = len(full_text)
        
        content = full_text[start_idx:end_idx]
        
        # Cleaning: Remove page numbers, footers, admin names
        lines = content.split('\n')
        cleaned_lines = []
        for line in lines:
            if re.match(r'^-?\s*\d+\s*-?$', line.strip()): continue
            if "รวบรวมโดย" in line: continue
            if "แอดมินดิษฐ์" in line: continue
            cleaned_lines.append(line)
            
        final_content = "\n".join(cleaned_lines).strip()
        
        if final_content:
            filepath = os.path.join(output_dir, f"{filename}.txt")
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(final_content)
            print(f"Extracted: {filename}.txt ({len(final_content)} chars)")

if __name__ == "__main__":
    extract_content_v2("hr_book.txt", "study_materials")
