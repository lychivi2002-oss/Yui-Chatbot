import sys
from unittest.mock import MagicMock

if sys.platform != "win32":
    m = MagicMock()
    # Giả lập tất cả các module Windows thường gây lỗi
    for name in ["win32api", "win32con", "win32pipe", "pywintypes", "win32file", "win32event", "win32gui"]:
        sys.modules[name] = m


import chainlit as cl
import re
import asyncio
import time
import os 
import logging

from brain.modules_brain import YuiBrain 
from brain.emotion import EMOTION_SET



print("🚀 Đang khởi động Yui App...")
logger = logging.getLogger(__name__)

@cl.on_chat_start
async def start():
    brain = YuiBrain()
    # Tải kiến thức tĩnh từ file
    brain.cortex.ingest_static_knowledge("knowledge.txt") 
    cl.user_session.set("brain", brain)

    # Chuẩn bị câu chào buổi sáng dựa trên bối cảnh
    morning_msg = await brain.prepare_morning_greeting()
    
    # Mặc định dùng biểu cảm Wakeup khi khởi động
    wakeup_data = EMOTION_SET.get("Wakeup", EMOTION_SET.get("Neutral"))
    image_path = wakeup_data["image_file"]

    intro_image = cl.Image(path=image_path, name="yui_avatar", display="inline")

    await cl.Message(
        content=morning_msg if morning_msg else "[Emotion: Wakeup] Oa... Chào buổi sáng nhé.",
        elements=[intro_image]
    ).send()

@cl.on_message
async def main(message: cl.Message):
    brain = cl.user_session.get("brain")
    if not brain:
        await cl.Message(content="❌ Lỗi: Brain chưa khởi động.").send()
        return

    if cl.user_session.get("typing"): return 
    cl.user_session.set("typing", True)

    try:
        # Xử lý thời gian phản hồi
        last_time = cl.user_session.get("last_interaction", time.time())
        current_time = time.time()
        duration = current_time - last_time
        cl.user_session.set("last_interaction", current_time)

        system_note = ""
        if 0 < duration < 2.0: system_note = "[Ghi chú: User đang rất hào hứng]"
        elif duration > 43200: system_note = "[Ghi chú: User đã vắng mặt rất lâu]"

        final_input = f"{message.content} {system_note}"

        # --- GỌI BRAIN (PHẦN QUAN TRỌNG) ---
        result = await brain.think_and_reply(final_input)
        clean_text = result.get("content", "...")
        img_path = result.get("image") or EMOTION_SET["Neutral"]["image_file"]
        
        # Xử lý xóa tag [Emotion: ...] khỏi nội dung hiển thị
        clean_text = re.sub(r"\[Emotion:\s*[^\]]+\]", "", clean_text).strip()

        # Hiển thị ảnh biểu cảm
        elements = [cl.Image(path=img_path, name="yui_images", display="inline")] if os.path.exists(img_path) else []
        
        # Khởi tạo Message để Stream chữ
        msg = cl.Message(content="", elements=elements)
        
        # Stream chữ ra màn hình
        for char in clean_text:
            await msg.stream_token(char)
            # Tốc độ gõ (ông có thể giữ logic gõ linh hoạt của ông)
            await asyncio.sleep(0.01 if char not in ".?!" else 0.05)
        
        await msg.send()

    except Exception as e:
        logger.error(f"Lỗi hệ thống: {e}")
        await cl.Message(content=f"⚠️ Có chút trục trặc: {e}").send()
    finally:
        cl.user_session.set("typing", False)

@cl.on_chat_end
async def end():
    brain = cl.user_session.get("brain")
    if brain:
        print("🛑 User thoát. Đang viết nhật ký...")
        await brain.save_memory()