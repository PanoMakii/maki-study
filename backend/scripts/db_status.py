import sqlite3
from pathlib import Path

db_path = Path(__file__).resolve().parent.parent.parent / "data" / "db" / "maki_study.db"
conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)

docs = conn.execute("SELECT file_name, file_extension, extraction_status, page_or_slide_count, extracted_text_length FROM documents").fetchall()
print(f"Total documents processed in database: {len(docs)}")
for d in docs:
    print(f"  [{d[2]:<9}] {d[0][:45]:<45} | Pages: {d[3]:>4} | Text: {d[4]:>8} chars")

sections = conn.execute("SELECT COUNT(*) FROM document_sections").fetchone()[0]
topics = conn.execute("SELECT COUNT(*) FROM topics").fetchone()[0]
print(f"\nTotal Sections: {sections} | Total Topics: {topics}")
conn.close()
