import time
import datetime
import requests
import logging
import psutil

try:
    import win32api
    import win32gui
    HAS_WIN32 = True
except (ImportError, ModuleNotFoundError):
    HAS_WIN32 = False

    win32gui = None
    win32api = None
    
logger = logging.getLogger(__name__)

class Senses:
    def __init__(self):
        # Thông tin môi trường
        self._last_weather_update = 0
        self._cached_weather = "Chưa cập nhật"
        self.weather_url = "https://wttr.in/Vietnam?format=%l:+%c+%t"
        
        # Theo dõi hoạt động
        self._coding_start_time = None
        self._total_coding_seconds = 0
        self._entertainment_start_time = None
        self._total_entertainment_seconds = 0
        
        # Sức khỏe hệ thống & người dùng
        self._cpu_stress_count = 0
        self._last_water_time = time.time()

    def _update_weather(self):
        """Cập nhật thời tiết với cooldown 30 phút để tránh spam API"""
        current_ts = time.time()
        if (current_ts - self._last_weather_update > 1800) or (self._cached_weather == "Chưa cập nhật"):
            try:
                headers = {"User-Agent": "Mozilla/5.0"}
                response = requests.get(self.weather_url, headers=headers, timeout=5)
                if response.status_code == 200:
                    self._cached_weather = response.text.strip()
                    self._last_weather_update = current_ts # Đã sửa lỗi typo typo _class_
                    logger.info(f"Weather updated: {self._cached_weather}")
            except Exception as e:
                logger.warning(f"Sense Weather Error: {e}")

    def _update_activity_status(self):
        """Nhận diện hành vi code vs giải trí"""
        if not HAS_WIN32 or win32gui is None or win32api is None:
            return
        
        try:
            window_handle = win32gui.GetForegroundWindow()
            if not window_handle: return
            
            window_title = win32gui.GetWindowText(win32gui.GetForegroundWindow())
            
            # Kiểm tra tương tác thực tế (tránh máy treo)
            last_input_ms = win32api.GetLastInputInfo()
            idle_time_sec = (win32api.GetTickCount() - last_input_ms) / 1000.0
            
            # 1. Logic cho VS Code
            is_coding = "Visual Studio Code" in window_title
            if is_coding and idle_time_sec < 300:
                if self._coding_start_time is None: self._coding_start_time = time.time()
                self._total_coding_seconds = int(time.time() - self._coding_start_time)
            else:
                self._coding_start_time = None
                self._total_coding_seconds = 0

            # 2. Logic cho Giải trí/Lướt web
            media_keywords = ["YouTube", "Netflix", "Chrome", "Facebook", "Báo"]
            is_media = any(kw in window_title for kw in media_keywords)
            if is_media and idle_time_sec < 300:
                if self._entertainment_start_time is None: self._entertainment_start_time = time.time()
                self._total_entertainment_seconds = int(time.time() - self._entertainment_start_time)
            else:
                self._entertainment_start_time = None
                self._total_entertainment_seconds = 0
        except Exception as e:
            logger.warning(f"Activity Tracking Error: {e}")

    def _get_system_health(self):
        """Theo dõi 'nhịp tim' CPU cho máy cũ"""
        cpu_usage = psutil.cpu_percent(interval=None)
        if cpu_usage > 80:
            self._cpu_stress_count += 1
        else:
            self._cpu_stress_count = 0
            
        if self._cpu_stress_count > 5:
            return f"Nóng ({cpu_usage}%)"
        return f"Ổn định ({cpu_usage}%)"

    def get_period_of_day(self, hour):
        """Phân loại buổi trong ngày"""
        if 5 <= hour < 10: return "Sáng sớm"
        if 10 <= hour < 12: return "Trưa"
        if 12 <= hour < 18: return "Chiều"
        if 18 <= hour < 22: return "Tối"
        return "Đêm muộn"

    def get_live_context(self):
        """Đóng gói toàn bộ 'giác quan' vào ngữ cảnh gửi cho AI"""
        self._update_weather()
        self._update_activity_status()
        health = self._get_system_health()
        
        # Xử lý thời gian
        now = datetime.datetime.now()
        period = self.get_period_of_day(now.hour)
        weekday_map = {0:"Thứ Hai", 1:"Thứ Ba", 2:"Thứ Tư", 3:"Thứ Năm", 4:"Thứ Sáu", 5:"Thứ Bảy", 6:"Chủ Nhật"}
        
        # Kiểm tra nhắc uống nước (mỗi 45 phút)
        need_water = (time.time() - self._last_water_time) > (45 * 60)
        
        coding_min = self._total_coding_seconds // 60
        media_min = self._total_entertainment_seconds // 60

        if not HAS_WIN32:
            activity_text = "Đang chạy trong môi trường bảo mật (Docker)"
        else:
            activity_text = "Code liên tục" + str(coding_min) + "phút" if coding_min > 0 else ("Giải trí " + str(media_min) + " phút" if media_min > 0 else "Nghỉ ngơi")

        live_context = f"""
[REALTIME ENVIRONMENT CONTEXT]
- Time: {now.strftime("%H:%M")} ({weekday_map[now.weekday()]}, {now.strftime("%d/%m/%Y")})
- Period: {period}
- Weather: {self._cached_weather}
- System Health: {health}
- Activity: {"Code liên tục " + str(coding_min) + " phút" if coding_min > 0 else ("Giải trí " + str(media_min) + " phút" if media_min > 0 else "Nghỉ ngơi")}
- Water Reminder: {"Yêu cầu người dùng uống nước ngay!" if need_water else "Đã uống đủ"}

[INSTRUCTION: Sử dụng ngữ cảnh trên để cá nhân hóa câu trả lời theo Persona Tsundere. Nếu thấy máy Nóng hoặc người dùng Code/Giải trí quá lâu, hãy mắng nhẹ và nhắc họ nghỉ ngơi hoặc uống nước.]
"""
        return live_context
        

        
