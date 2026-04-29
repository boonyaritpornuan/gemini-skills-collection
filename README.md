# Gemini Skills Collection 🚀

คลังรวมความสามารถ (Skills) และสคริปต์อัตโนมัติสำหรับ Gemini CLI เพื่อเพิ่มประสิทธิภาพในการทำงาน การเรียนรู้ และการจัดการสื่อ

## 📂 โครงสร้าง Repository

```text
.
├── agent-skills/          # สกิลสำหรับ Google Cloud และ Agent Platform
├── gemini-skills/         # สกิลพื้นฐานและสกิลเสริมสำหรับ Gemini CLI
│   └── mcc-tts-generator/ # ระบบสร้างเสียงอ่านภาษาไทย (MCC TTS)
├── exam-tutor/            # สกิลช่วยเตรียมสอบและสกัดเนื้อหาจากเอกสาร
└── scripts/               # สคริปต์เอนกประสงค์ (API, Astrology, Utility)
```

---

## 🛠️ วิธีการใช้งาน

### 1. การติดตั้ง Skills
หากต้องการนำสกิลเหล่านี้ไปใช้ใน Gemini CLI ของคุณ ให้คัดลอกโฟลเดอร์สกิลที่ต้องการไปยังตำแหน่งที่ถูกต้อง:

*   **Gemini Skills**: คัดลอกไปที่ `~/.gemini/skills/`
*   **Agent Skills**: คัดลอกไปที่ `~/.agents/skills/`

**ตัวอย่าง:**
```bash
cp -r gemini-skills/mcc-tts-generator ~/.gemini/skills/
```

### 2. สกิลเด่นและการใช้งาน

#### 🎙️ MCC TTS Generator (`gemini-skills/mcc-tts-generator`)
ใช้สำหรับแปลงข้อความภาษาไทยเป็นเสียงอ่านคุณภาพสูง (Microsoft Neural Voices)
*   **สคริปต์หลัก**: `scripts/generate_mcc_tts.py`
*   **สคริปต์เสริม**: อยู่ใน `extra-scripts/` เช่น `create_podcast_v3.py` สำหรับสร้างไฟล์พอดแคสต์ และ `clean_for_tts.py` สำหรับทำความสะอาดข้อความก่อนแปลงเป็นเสียง

#### 🎓 Exam Tutor (`exam-tutor/`)
ช่วยสรุปเนื้อหาและสร้างคำถามสำหรับการเตรียมสอบ
*   **การใช้งาน**: เรียกใช้ผ่านคำสั่ง `activate_skill exam-tutor` ใน Gemini CLI
*   **เครื่องมือเสริม**: ใน `extra-scripts/` มีสคริปต์ `ultra_clean_extract.py` และ `extract_sections.py` สำหรับแยกเนื้อหาจากไฟล์ PDF/TXT ขนาดใหญ่ให้เป็นส่วนๆ อย่างเป็นระบบ

#### 🐍 General Scripts (`scripts/`)
*   `call_openrouter.py`: ตัวอย่างการเรียกใช้ API ผ่าน OpenRouter
*   `convert_astrology.py`: สคริปต์สำหรับประมวลผลข้อมูลทางโหราศาสตร์

---

## 📋 ความต้องการของระบบ (Prerequisites)
*   **Python 3.x**
*   **FFmpeg**: จำเป็นสำหรับสกิลสร้างเสียง (`pkg install ffmpeg`)
*   **Python Libraries**: `requests`, `pydub`, `tqdm` (ติดตั้งผ่าน `pip install`)

## ✍️ ผู้ดูแล
*   **Username**: boonyaritpornuan
*   **Repository**: [gemini-skills-collection](https://github.com/boonyaritpornuan/gemini-skills-collection)
