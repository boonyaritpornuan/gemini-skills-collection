import os

def extract_by_range(input_file, ranges, output_dir):
    with open(input_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    os.makedirs(output_dir, exist_ok=True)
    
    for filename, start_line, end_line in ranges:
        # Adjustment for 0-indexed and line numbers
        content = lines[start_line-1 : end_line]
        
        # Intermediate cleaning
        cleaned = []
        for line in content:
            l = line.strip()
            if not l: continue
            if "รวบรวม" in l or "แอดมิน" in l: continue
            if any(x in l for x in ["...........","----------","__________"]): continue
            # Basic page number filter
            if l.startswith("- ") and l.endswith(" -"): continue
            cleaned.append(l)
            
        with open(os.path.join(output_dir, f"{filename}.txt"), 'w', encoding='utf-8') as f:
            f.write("\n".join(cleaned))
        print(f"Extracted Range: {filename}.txt ({len(cleaned)} lines)")

# Precise ranges identified from scanning hr_book.txt
# (Title, Start Line, End Line)
study_ranges = [
    ("01_ประมวลจริยธรรม", 80, 125),
    ("02_พรบ_ข้อมูลข่าวสาร", 214, 915),
    ("03_พรบ_การศึกษาแห่งชาติ", 920, 1190),
    ("04_การบริหารภาครัฐดิจิทัล", 1435, 1720),
    ("05_พรบ_ระเบียบบริหารราชการ_ศธ", 1810, 2200),
    ("06_พรบ_ระเบียบข้าราชการครู", 2307, 2590),
    ("07_พรบ_บริหารกิจการบ้านเมืองที่ดี", 3350, 3700),
    ("08_ระเบียบงานสารบรรณ", 4850, 5200),
    ("09_ระเบียบการลา", 6150, 6300),
    ("10_ยุทธศาสตร์ชาติ", 6450, 7500),
    ("11_วิสัยทัศน์_สพฐ", 10000, 10200),
    ("12_การวางแผนอัตรากำลัง", 10250, 10500),
    ("13_การบริหารทรัพยากรบุคคล", 10550, 11000),
    ("14_การรักษาความลับ", 11200, 11500),
    ("15_การรักษาความปลอดภัย", 11600, 11800)
]

extract_by_range("hr_book.txt", study_ranges, "study_materials_final_v4")
