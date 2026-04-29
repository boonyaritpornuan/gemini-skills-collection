import re
import os

def clean_thai_text_v2(text):
    # 1. Fix SARA AM (Correctly combine ํ + า into ำ)
    # \u0e4d is Nikhahit ( ํ ) and \u0e32 is Lakkhang ( า )
    text = text.replace('\u0e4d\u0e32', '\u0e33')
    
    # 2. Fix spaces inside words (Common OCR issue: 'ข้ อมูล' -> 'ข้อมูล')
    # This regex looks for a Thai vowel/tone mark followed by a space and another Thai char
    text = re.sub(r'([ก-ฮ]ง?[\u0e30-\u0e4e])\s+([ก-ฮ])', r'\1\2', text)
    
    # 3. Remove dots/lines used for TOC or decoration
    text = re.sub(r'\.{2,}', '', text)
    text = re.sub(r'_{2,}', '', text)
    text = re.sub(r'…{1,}', '', text)
    
    # 4. Remove common footers/headers and admin names
    text = re.sub(r'รวบรวมและจัดทาโดย.*', '', text)
    text = re.sub(r'แอดมินดิษฐ์.*', '', text)
    text = re.sub(r'ควรจา', '', text)
    text = re.sub(r'ออกบ่อย', '', text)
    
    # 5. Remove Page Numbers
    text = re.sub(r'^\s*-?\s*\d+\s*-?\s*$', '', text, flags=re.MULTILINE)
    text = re.sub(r'หน้า\s+\d+', '', text)
    
    # 6. Merge broken lines
    lines = text.split('\n')
    refined_lines = []
    current_line = ""
    
    for line in lines:
        line = line.strip()
        if not line:
            if current_line:
                refined_lines.append(current_line)
                current_line = ""
            continue
            
        if current_line:
            # If current line ends with a Thai char and next starts with one, merge
            # Unless it looks like a bullet point (number + dot or number + bracket)
            if re.match(r'^\d+[\.\)]', line):
                refined_lines.append(current_line)
                current_line = line
            else:
                current_line += " " + line
        else:
            current_line = line
            
    if current_line:
        refined_lines.append(current_line)
        
    text = "\n\n".join(refined_lines)
    
    # 7. Final cleanup
    text = re.sub(r' {2,}', ' ', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    return text.strip()

def process_all_files_v2(input_dir, output_dir):
    os.makedirs(output_dir, exist_ok=True)
    files = [f for f in os.listdir(input_dir) if f.endswith('.txt')]
    
    for filename in files:
        input_path = os.path.join(input_dir, filename)
        output_path = os.path.join(output_dir, filename)
        
        with open(input_path, 'r', encoding='utf-8') as f:
            raw_text = f.read()
            
        cleaned_text = clean_thai_text_v2(raw_text)
        
        # Keep the title at the top
        title = filename.replace('.txt', '').replace('_', ' ')
        final_text = f"หัวข้อ: {title}\n\n{cleaned_text}"
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(final_text)
        print(f"Cleaned (V2): {filename}")

if __name__ == "__main__":
    process_all_files_v2("study_materials_final", "study_materials_cleaned_v2")
