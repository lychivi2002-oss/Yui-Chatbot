# run_client.py
import requests

while True:
    msg = input("Bạn: ")
    if msg.lower() == "exit": break
    
    # Gửi tin đến API đang chạy ngầm
    try:
        response = requests.post("http://localhost:8000/chat", json={"message": msg})
        data = response.json()
        print(f"Yui ({data['emotion_tag']}): {data['content']}")
    except:
        print("Lỗi: Chưa bật file API.py hoặc Server bị tắt!")