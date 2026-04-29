import os
import re

def consolidate_files():
    source_dir = "/sdcard/Download/เตรียมสอบนักทรัพยากรบุคคล_Clean_v5"
    final_output_dir = "/sdcard/Download/เตรียมสอบนักทรัพยากรบุคคล_FINAL_TEXT"
    os.makedirs(final_output_dir, exist_ok=True)
    
    files = sorted([f for f in os.listdir(source_dir) if f.endswith(".txt")])
    
    # Categorize files by content keywords
    categories = {
        "01_การศึกษาแห่งชาติ": ["การศึกษาแห่งชาติ"],
        "02_ข้อมูลข่าวสาร": ["ข้อมูลข่าวสาร"],
        "03_ระเบียบข้าราชการครู": ["ข้าราชการครู"],
        "04_ระเบียบบริหารราชการ_ศธ": ["ระเบียบบริหารราชการ"],
        "05_การบริหารงานดิจิทัล": ["ดิจิทัล"],
        "06_บริหารกิจการบ้านเมืองที่ดี": ["บริหารกิจการบ้านเมืองที่ดี"],
        "07_งานสารบรรณ": ["งานสารบรรณ"],
        "08_การลา": ["การลา"],
        "09_การรักษาความลับ": ["รักษาความลับ"],
        "10_การรักษาความปลอดภัย": ["รักษาความปลอดภัย"],
        "11_ยุทธศาสตร์ชาติ": ["ยุทธศาสตร์ชาติ"]
    }
    
    for cat_name, keywords in categories.items():
        cat_content = []
        for filename in files:
            if any(kw in filename for kw in keywords):
                with open(os.path.join(source_dir, filename), 'r', encoding='utf-8') as f:
                    cat_content.append(f.read())
        
        if cat_content:
            final_text = "\n\n--- ต่อ ---\n\n".join(cat_content)
            # Final touch: Remove any leftover multiple choice residues
            final_text = re.sub(r'^[ก-ง]\..*', '', final_text, flags=re.MULTILINE)
            
            output_file = os.path.join(final_output_dir, f"{cat_name}.txt")
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(final_text)
            print(f"Consolidated: {cat_name}.txt")

consolidate_files()
