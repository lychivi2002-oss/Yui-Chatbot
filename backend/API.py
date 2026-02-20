from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from fastapi.responses import StreamingResponse 

import logging
import time
import sqlite3
import uuid
import json
import asyncio
from typing import List, Optional

# Import não bộ
from brain.modules_brain import YuiBrain

# --- CẤU HÌNH DATABASE (SQLITE) ---
DB_NAME = "chat_history.db"

def init_db():
    """Khởi tạo database nếu chưa có"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    # Bảng lưu phiên chat (Sessions) - Đã đúng
    c.execute('''CREATE TABLE IF NOT EXISTS sessions
                 (id TEXT PRIMARY KEY, title TEXT, character_id TEXT, created_at REAL)''')
    
    # Bảng lưu tin nhắn (Messages) 
    c.execute('''CREATE TABLE IF NOT EXISTS messages
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, session_id TEXT, sender TEXT, content TEXT, attachment TEXT, created_at REAL)''')
    conn.commit()
    conn.close()

# Chạy tạo DB ngay khi khởi động
init_db()

# --- KHỞI TẠO APP ---
app = FastAPI(title="Yui AI Assistant API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Mount thư mục ảnh (QUAN TRỌNG)
app.mount("/images", StaticFiles(directory="yui_images"), name="images")

# Khởi tạo các nhân cách
brains = {
    "yui": YuiBrain(),
    "moe": YuiBrain() 
}

# --- MODELS ---
class ChatRequest(BaseModel):
    message: str
    character_id: str = "yui"
    session_id: Optional[str] = None 

class HistoryItem(BaseModel):
    id: str
    title: str
    character_id: str
    timestamp: float

# --- API ENDPOINTS ---

@app.get("/history", response_model=List[HistoryItem])
async def get_history():
    """Lấy danh sách các cuộc trò chuyện cũ"""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM sessions ORDER BY created_at DESC")
    rows = c.fetchall()
    conn.close()
    
    return [
        HistoryItem(
            id=row["id"], 
            title=row["title"], 
            character_id=row["character_id"], 
            timestamp=row["created_at"]
        ) for row in rows
    ]

@app.get("/history/{session_id}")
async def get_session_messages(session_id: str):
    """Lấy chi tiết tin nhắn của một phiên"""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM messages WHERE session_id = ? ORDER BY id ASC", (session_id,))
    rows = c.fetchall()
    conn.close()
    
    messages = []
    for row in rows:
        messages.append({
            "id": row["id"],
            "sender": row["sender"],
            "text": row["content"],
            "attachment": row["attachment"]
        })
    return messages

@app.delete("/history/{session_id}")
async def delete_session(session_id: str):
    """Xóa một cuộc trò chuyện"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("DELETE FROM sessions WHERE id = ?", (session_id,))
    c.execute("DELETE FROM messages WHERE session_id = ?", (session_id,))
    conn.commit()
    conn.close()
    return {"status": "deleted"}

@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    """Xử lý chat với hiệu ứng Streaming (Máy đánh chữ)"""
    char_id = request.character_id.lower()
    brain = brains.get(char_id, brains["yui"])
    
    # 1. Xử lý Session ID
    session_id = request.session_id
    
    # --- GIAI ĐOẠN 1: LƯU TIN NHẮN USER (Nhanh gọn) ---
    try:
        with sqlite3.connect(DB_NAME) as conn:
            c = conn.cursor()
            if not session_id:
                session_id = str(uuid.uuid4())
                title = request.message[:30] + "..." if len(request.message) > 30 else request.message
                c.execute("INSERT INTO sessions (id, title, character_id, created_at) VALUES (?, ?, ?, ?)", 
                          (session_id, title, char_id, time.time()))
            
            c.execute("INSERT INTO messages (session_id, sender, content, created_at) VALUES (?, ?, ?, ?)",
                      (session_id, "user", request.message, time.time()))
            conn.commit()
    except Exception as e:
        logger.error(f"Lỗi DB User: {e}")
        raise HTTPException(status_code=500, detail="Lỗi lưu tin nhắn")

    # --- GIAI ĐOẠN 2: HÀM GENERATOR (Trái tim của Streaming) ---
    async def response_stream():
        try:
            # A. Gọi AI suy nghĩ (Vẫn phải đợi đoạn này)
            brain_response = await brain.think_and_reply(request.message)
            
            full_content = brain_response.get("content", "")
            media_elements = brain_response.get("elements", [])
            
            # B. Gửi Metadata trước (Session ID, Avatar mới, v.v.)
            # Gửi dạng JSON trên 1 dòng để Frontend dễ cắt
            meta_data = {
                "type": "meta",
                "session_id": session_id,
                "image": brain_response.get("image"),
                "elements": media_elements
            }
            yield json.dumps(meta_data) + "\n"

            # C. Cắt nhỏ nội dung và gửi từ từ (Hiệu ứng máy đánh chữ)
            chunk_size = 5
            for i in range(0, len(full_content), chunk_size):
                chunk = full_content[i:i+chunk_size]
                # Gửi gói tin chứa token
                yield json.dumps({"type": "token", "content": chunk}) + "\n"
                await asyncio.sleep(0.02) 

            # D. Lưu vào DB sau khi Stream xong
            with sqlite3.connect(DB_NAME) as conn:
                c = conn.cursor()
                attachment = media_elements[0] if media_elements else None
                c.execute("INSERT INTO messages (session_id, sender, content, attachment, created_at) VALUES (?, ?, ?, ?, ?)",
                          (session_id, "ai", full_content, attachment, time.time()))
                conn.commit()
                
        except Exception as e:
            logger.error(f"Stream Error: {e}")
            yield json.dumps({"type": "error", "content": "Lỗi hệ thống"}) + "\n"

    # 3. Trả về StreamingResponse
    return StreamingResponse(response_stream(), media_type="application/x-ndjson")