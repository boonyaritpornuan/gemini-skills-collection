import re
import os

def extract_content_v3(input_file, output_dir):
    with open(input_file, 'r', encoding='utf-8') as f:
        full_text = f.read()

    # Define sections with precise Start and Stop patterns
    # Using more robust matching to handle multiple occurrences (TOC vs Content)
    sections_config = [
        {
            "id": "01_ประมวลจริยธรรมข้าราชการครู",
            "start": r"ประมวลจริยธรรมข้าราชการครูและบุคลากรทางการศึกษา",
            "stop": r"แนวข้อสอบประมวลจริยธรรม",
            "occurrence": -1 # Last occurrence is usually content
        },
        {
            "id": "02_พรบ_ข้อมูลข่าวสาร_2540",
            "start": r"พระราชบัญญัติข้อมูลข่าวสารของราชการ พ.ศ. 2540",
            "stop": r"แนวข้อสอบ พ.ร.บ.ข้อมูลข่าวสาร",
            "occurrence": -1
        },
        {
            "id": "03_พรบ_การศึกษาแห่งชาติ",
            "start": r"สรุปสาระสําคัญพระราชบัญญัติการศึกษาแห่งชาติ",
            "stop": r"แนวข้อสอบพระราชบัญญัติการศึกษาแห่งชาติ",
            "occurrence": -1
        },
        {
            "id": "04_การบริหารภาครัฐดิจิทัล",
            "start": r"พระราชบัญญัติ การบริหารงานและการให้บริการภาครัฐผ่านระบบดิจิทัล",
            "stop": r"แนวข้อสอบพระราชบัญญัติการบริหารงานและการให้บริการภาครัฐผ่านระบบดิจิทัล",
            "occurrence": -1
        },
        {
            "id": "05_พรบ_ระเบียบข้าราชการครู",
            "start": r"สรุปสาระสําคัญพระราชบัญญัติระเบียบข้าราชการครูและบุคลากรทางการศึกษา",
            "stop": r"แนวข้อสอบพระราชบัญญัติระเบียบข้าราชการครู",
            "occurrence": -1
        },
        {
            "id": "06_พรบ_ระเบียบบริหารราชการ_ศธ",
            "start": r"สรุปสาระสําคัญพระราชบัญญัติระเบียบบริหารราชการ กระทรวงศึกษาธิการ",
            "stop": r"แนวข้อข้อสอบพระราชบัญญัติระเบียบบริหารราชการ",
            "occurrence": -1
        },
        {
            "id": "07_พรบ_บริหารกิจการบ้านเมืองที่ดี",
            "start": r"พระราชกฤษฎีกาว่าด้วยหลักเกณฑ์และวิธีการบริหารกิจการบ้านเมืองที่ดี",
            "stop": r"แนวข้อสอบพระราชกฤษฎีกาว่าด้วยหลักเกณฑ์และวิธีการบริหารกิจการบ้านเมืองที่ดี",
            "occurrence": -1
        },
        {
            "id": "08_ระเบียบงานสารบรรณ",
            "start": r"ระเบียบสํานักนายกรัฐมนตรีว่าด้วยงานสารบรรณ",
            "stop": r"แนวข้อสอบระเบียบสํานักนายกรัฐมนตรีว่าด้วยงานสารบรรณ",
            "occurrence": -1
        },
        {
            "id": "09_ระเบียบการลาข้าราชการ",
            "start": r"สรุปสาระสําคัญระเบียบสํานักนายกรัฐมนตรีว่าด้วยการลาของข้าราชการ",
            "stop": r"แนวข้อสอบระเบียบสํานักนายกรัฐมนตรี ว่าด้วยการลาของข้าราชการ",
            "occurrence": -1
        },
        {
            "id": "10_ยุทธศาสตร์ชาติ_20ปี",
            "start": r"กรอบยุทธศาสตร์ชาติระยะ 20 ปี",
            "stop": r"แนวข้อสอบยุทธศาสตร์ชาติ 20 ปี",
            "occurrence": -1
        },
        {
            "id": "11_วิสัยทัศน์_สพฐ_และ_ศธ",
            "start": r"ความรู้เกี่ยวกับ วิสัยทัศน์ พันธกิจ โครงสร้าง อํานาจหน้าที่ ภารกิจ",
            "stop": r"แนวข้อสอบ",
            "occurrence": -1
        },
        {
            "id": "12_การวางแผนอัตรากำลัง",
            "start": r"ความรู้เกี่ยวกับการวางแผนอัตรากําลัง การสรรหาและบรรจุแต่งตั้ง",
            "stop": r"แนวข้อสอบ",
            "occurrence": -1
        },
        {
            "id": "13_การบริหารทรัพยากรบุคคลภาครัฐ",
            "start": r"ความรู้เกี่ยวกับการบริหารและพัฒนาทรัพยากรบุคคลภาครัฐ",
            "stop": r"ระเบียบสํานักนายกรัฐมนตรีว่าด้วยการรักษาความลับ",
            "occurrence": -1
        },
        {
            "id": "14_การรักษาความลับทางราชการ",
            "start": r"ระเบียบสํานักนายกรัฐมนตรีว่าด้วยการรักษาความลับของทางราชการ",
            "stop": r"แนวข้อสอบระเบียบสํานักนายกรัฐมนตรีว่าด้วยการรักษาความลับ",
            "occurrence": -1
        },
        {
            "id": "15_การรักษาความปลอดภัยแห่งชาติ",
            "start": r"ระเบียบสํานักนายกรัฐมนตรีว่าด้วยการรักษาความปลอดภัยแห่งชาติ",
            "stop": r"แนวข้อสอบระเบียบสํานักนายกรัฐมนตรีว่าด้วยการรักษาความปลอดภัยแห่งชาติ",
            "occurrence": -1
        }
    ]

    os.makedirs(output_dir, exist_ok=True)
    
    for section in sections_config:
        filename = section["id"]
        start_pat = section["start"]
        stop_pat = section["stop"]
        
        # Find all matches for start pattern
        matches = list(re.finditer(start_pat, full_text))
        if not matches:
            print(f"Skipping {filename}: Start pattern not found")
            continue
            
        # Select occurrence
        match_idx = section["occurrence"]
        if match_idx < 0:
            # Handle negative indexing for matches
            start_idx = matches[len(matches) + match_idx].start()
        else:
            start_idx = matches[match_idx].start()
            
        # Search for stop pattern AFTER start index
        search_area = full_text[start_idx:]
        stop_match = re.search(stop_pat, search_area)
        
        if stop_match:
            end_idx = start_idx + stop_match.start()
        else:
            # If no stop match, look for the next major section start
            # or just take a large chunk if it's the last one
            end_idx = len(full_text)
            # Try to find a sensible end (next section or large gap)
            # This is a fallback
            
        content = full_text[start_idx:end_idx]
        
        # Cleaning: Remove page numbers, footers, admin names
        lines = content.split('\n')
        cleaned_lines = []
        for line in lines:
            line_strip = line.strip()
            # Skip empty
            if not line_strip: continue
            # Skip page numbers like "- 12 -" or "12" on its own line
            if re.match(r'^[\-\s]*\d+[\-\s]*$', line_strip): continue
            # Skip common footers/headers
            if "รวบรวม" in line_strip or "แอดมิน" in line_strip: continue
            # Skip dots used in TOC
            if line_strip.count('.') > 10: continue
            
            cleaned_lines.append(line)
            
        final_content = "\n".join(cleaned_lines).strip()
        
        if final_content:
            filepath = os.path.join(output_dir, f"{filename}.txt")
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(final_content)
            print(f"Extracted: {filename}.txt ({len(final_content)} chars)")

if __name__ == "__main__":
    extract_content_v3("hr_book.txt", "study_materials_v3")
