import sys
import os
import json
import datetime
import pickle

# Add pythaidate clone path
sys.path.append(os.path.join('/data/data/com.termux/files/home/test_clone'))

try:
    from pythaidate import to_julianday
    from rank_bm25 import BM25Okapi
except ImportError:
    print("Error: Missing pythaidate or rank_bm25. Run pip install.")
    sys.exit(1)

INDEX_FILE = '/data/data/com.termux/files/home/.gemini/skills/divine-boardroom/assets/astrology_index.pkl'
CHUNKS_FILE = '/data/data/com.termux/files/home/.gemini/skills/divine-boardroom/assets/astrology_chunks.json'

def tokenize(text):
    text = text.lower()
    return [text[i:i+2] for i in range(len(text)-1)] if len(text) > 1 else list(text)

def get_astrology_context():
    now = datetime.date.today()
    be_year = now.year + 543
    cs_year = be_year - 1181
    mahabot_remainder = cs_year % 7
    mahabot_positions = {
        0: "ธงชัย (Thongchai)",
        1: "อัตตะ (Atma)",
        2: "หินะ (Hina)",
        3: "ธนัง (Tanang)",
        4: "ปิตา (Pita)",
        5: "มาตา (Mata)",
        6: "โภคา (Phoka)"
    }
    
    day_names = ["จันทร์", "อังคาร", "พุธ", "พฤหัสบดี", "ศุกร์", "เสาร์", "อาทิตย์"]
    day_name = day_names[now.weekday()]
    
    kalyoke = "ปกติ"
    if day_name == "พุธ": kalyoke = "วันธงชัย"
    elif day_name == "เสาร์": kalyoke = "วันอธิบดี"
    elif day_name == "จันทร์": kalyoke = "วันอุบาทว์"
    elif day_name == "พฤหัสบดี": kalyoke = "วันโลกาวินาศ"
    
    return f"""=== บริบทดวงดาวปัจจุบัน (Astrological Data) ===
วันที่: {now.strftime('%d %m %Y')}
วัน: {day_name}
พุทธศักราช: {be_year}
จุลศักราช (CS): {cs_year}
เกณฑ์มหาบท: {mahabot_positions.get(mahabot_remainder, "ไม่ทราบ")}
กาลโยค: {kalyoke}
"""

def query_rag(query, top_k=3):
    if not os.path.exists(INDEX_FILE) or not os.path.exists(CHUNKS_FILE):
        return "ไม่พบตำราพรหมชาติในคลังความรู้ (Missing knowledge base)."
        
    with open(INDEX_FILE, 'rb') as f:
        bm25 = pickle.load(f)
        
    with open(CHUNKS_FILE, 'r', encoding='utf-8') as f:
        chunks = json.load(f)
        
    tokenized_query = tokenize(query)
    doc_scores = bm25.get_scores(tokenized_query)
    
    top_n = sorted(range(len(doc_scores)), key=lambda i: doc_scores[i], reverse=True)[:top_k]
    
    results = "=== คัมภีร์ที่เกี่ยวข้อง (RAG Knowledge) ===\n"
    for i in top_n:
        if doc_scores[i] > 0:
            results += f"\n[จากตำรา: {chunks[i]['source']}]\n{chunks[i]['content']}\n"
            
    return results

if __name__ == "__main__":
    query = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else ""
    output = get_astrology_context()
    
    if query:
        output += "\n" + query_rag(query)
        
    print(output)
