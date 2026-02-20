import sqlite3
import os

# Cấu hình đường dẫn
TXT_PATH = "data/memory.txt"  
DB_PATH = "data/yui_memory.db" 

def migrate():
    if not os.path.exists(TXT_PATH):
        print(" Không tìm thấy file memory.txt")
        return

    # 1. Đọc dữ liệu cũ
    print(" Đang đọc memory.txt...")
    with open(TXT_PATH, "r", encoding="utf-8") as f:
        lines = f.readlines()

    # 2. Kết nối DB mới
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Tạo bảng nếu chưa có (đề phòng)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS chat_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            role TEXT,
            content TEXT
        )
    ''')

    count = 0
    
    for line in lines:
        line = line.strip()
        if not line: continue
        
        cursor.execute("INSERT INTO chat_logs (role, content) VALUES (?, ?)", 
                       ("assistant", f"[KÝ ỨC CŨ]: {line}"))
        count += 1

    conn.commit()
    conn.close()


if __name__ == "__main__":
    migrate()