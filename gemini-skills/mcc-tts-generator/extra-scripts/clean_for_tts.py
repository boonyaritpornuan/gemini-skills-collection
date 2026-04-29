import re
import os

def clean_thai_text_for_tts(text):
    # 1. Remove dots/lines used for TOC or decoration
    text = re.sub(r'\.{3,}', '', text)
    text = re.sub(r'_{3,}', '', text)
    text = re.sub(r'…{2,}', '', text)
    
    # 2. Remove common footers/headers and admin names
    text = re.sub(r'รวบรวมและจัดทาโดย.*', '', text)
    text = re.sub(r'แอดมินดิษฐ์.*', '', text)
    text = re.sub(r'ควรจา', '', text) # Remove "Must remember" tags
    text = re.sub(r'ออกบ่อย', '', text) # Remove "Commonly asked" tags
    
    # 3. Remove Page Numbers (various formats)
    text = re.sub(r'^\s*-?\s*\d+\s*-?\s*$', '', text, flags=re.MULTILINE)
    text = re.sub(r'หน้า\s+\d+', '', text)
    
    # 4. Fix broken lines (merge lines that don't end with typical Thai sentence enders)
    # In Thai, we often look for lines that end with non-completion characters or start with continuation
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
            
        # If line ends with something that suggests it continues
        # (Very basic heuristic for Thai: if it's not a very short line or has specific endings)
        if current_line:
            # Check if we should merge with current_line
            # For now, let's just merge lines that are likely fragments
            if len(line) < 5 and re.match(r'^\d', line): # Bullet points, keep separate
                refined_lines.append(current_line)
                current_line = line
            else:
                current_line += " " + line
        else:
            current_line = line
            
    if current_line:
        refined_lines.append(current_line)
        
    text = "\n\n".join(refined_lines)
    
    # 5. Final spacing cleanup
    text = re.sub(r' {2,}', ' ', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    return text.strip()

def process_all_files(input_dir, output_dir):
    os.makedirs(output_dir, exist_ok=True)
    files = [f for f in os.listdir(input_dir) if f.endswith('.txt')]
    
    for filename in files:
        input_path = os.path.join(input_dir, filename)
        output_path = os.path.join(output_dir, filename)
        
        with open(input_path, 'r', encoding='utf-8') as f:
            raw_text = f.read()
            
        cleaned_text = clean_thai_text_for_tts(raw_text)
        
        # Add a clear Header for the TTS
        title = filename.replace('.txt', '').replace('_', ' ')
        final_text = f"หัวข้อ: {title}\n\n{cleaned_text}"
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(final_text)
        print(f"Cleaned: {filename}")

if __name__ == "__main__":
    process_all_files("study_materials_final", "study_materials_cleaned")
